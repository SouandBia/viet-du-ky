import asyncio
import os
from contextlib import asynccontextmanager
from secrets import token_hex
from threading import Thread
from uuid import UUID, uuid4

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import settings
from app.database.session import many, one, query, sessions
from app.main import app
from app.modules.economy.tick import current_slot, run_tick
from app.modules.land.service import grant_starter
from app.modules.world.seed import seed

pytestmark = pytest.mark.skipif(
    os.getenv("VDKY_INTEGRATION") != "1",
    reason="requires disposable PostgreSQL/PostGIS DB",
)


def idempotency():
    return {"Idempotency-Key": str(uuid4())}


@pytest.fixture
async def db():
    redis_server = None
    if os.getenv("VDKY_FAKE_REDIS") == "1":
        from fakeredis import TcpFakeServer

        redis_server = TcpFakeServer(
            ("127.0.0.1", int(os.getenv("VDKY_FAKE_REDIS_PORT", "56379")))
        )
        Thread(target=redis_server.serve_forever, daemon=True).start()
    try:
        async with sessions()() as session, session.begin():
            await seed(session)
            await seed(session)
        yield sessions()
    finally:
        await sessions().kw["bind"].dispose()
        if redis_server:
            redis_server.shutdown()
            redis_server.server_close()


@asynccontextmanager
async def person(host="127.0.0.1"):
    async with AsyncClient(
        transport=ASGITransport(app=app, client=(host, 123)),
        base_url="http://localhost",
        headers={"Origin": settings().origins[0]},
    ) as client:
        result = await client.post(
            "/api/v1/auth/register",
            json={
                "username": "t_" + token_hex(9),
                "display_name": "Kiểm thử",
                "password": "correct horse test battery",
            },
        )
        assert result.status_code == 201, result.text
        client.headers["Authorization"] = "Bearer " + result.json()["access_token"]
        me = (await client.get("/api/v1/me")).json()
        yield client, UUID(me["id"])


async def test_auth_land_wallet_concurrency(db):
    async with person() as (alice, alice_id), person() as (bob, bob_id):
        world = (await alice.get("/api/v1/world")).json()
        starters = [
            f
            for f in world["properties"]["features"]
            if f["properties"]["kind"] == "starter"
        ]
        assert len(starters) == 1
        starter_id = starters[0]["id"]
        async with db() as session, session.begin():
            assert (await grant_starter(session, alice_id)) == starter_id
        assert (await bob.get(f"/api/v1/scenes/{starter_id}")).status_code == 404
        for forbidden in ("protected-demo", "review-field"):
            failed = await alice.post(
                "/api/v1/land/lease",
                json={"property_id": forbidden},
                headers=idempotency(),
            )
            assert failed.json()["detail"] == "land_forbidden"
        # A unique plot ID keeps repeated runs independent.
        plot = "test-" + token_hex(8)
        async with db() as session, session.begin():
            await query(
                session,
                """
                INSERT INTO properties SELECT :plot,location_id,kind,label,rent,approved,source,shape
                FROM properties WHERE id='shops-east'
            """,
                plot=plot,
            )
        key_a, key_b = idempotency(), idempotency()
        results = await asyncio.gather(
            alice.post("/api/v1/land/lease", json={"property_id": plot}, headers=key_a),
            bob.post("/api/v1/land/lease", json={"property_id": plot}, headers=key_b),
        )
        assert sorted(r.status_code for r in results) == [200, 409], [
            r.text for r in results
        ]
        winner, loser, winning_key = (
            (alice, bob, key_a) if results[0].is_success else (bob, alice, key_b)
        )
        retry = await winner.post(
            "/api/v1/land/lease", json={"property_id": plot}, headers=winning_key
        )
        assert retry.json() == next(r.json() for r in results if r.is_success)
        conflict = await winner.post(
            "/api/v1/land/lease",
            json={"property_id": "workshop-north"},
            headers=winning_key,
        )
        assert conflict.json()["detail"] == "idempotency_conflict"
        assert (await loser.get("/api/v1/me")).json()["balance"] == 100
        balances = await asyncio.gather(*(c.get("/api/v1/me") for c in (alice, bob)))
        assert sorted(r.json()["balance"] for r in balances) == [75, 100]
        renew = await winner.post(
            "/api/v1/land/renew", json={"property_id": plot}, headers=idempotency()
        )
        assert renew.status_code == 200
        assert (
            await loser.post(
                "/api/v1/land/renew", json={"property_id": plot}, headers=idempotency()
            )
        ).status_code == 404

        cookie = alice.cookies.get("vdky_refresh")
        refreshed = await alice.post("/api/v1/auth/refresh")
        assert (
            refreshed.status_code == 200 and alice.cookies.get("vdky_refresh") != cookie
        )
        assert (
            await alice.post(
                "/api/v1/auth/refresh", headers={"Cookie": f"vdky_refresh={cookie}"}
            )
        ).status_code == 401
        assert (
            await alice.post(
                "/api/v1/auth/logout", headers={"Origin": "https://invalid.example"}
            )
        ).status_code == 403
        assert (await alice.post("/api/v1/auth/logout")).status_code == 204
        assert (await alice.get("/api/v1/me")).status_code == 401
        async with db() as session:
            rows = await many(
                session,
                """
                SELECT w.balance,sum(l.amount) AS total FROM wallet w JOIN ledger l USING(player_id)
                WHERE w.player_id IN (:alice,:bob) GROUP BY w.player_id,w.balance
            """,
                alice=alice_id,
                bob=bob_id,
            )
        assert len(rows) == 2 and all(row["balance"] == row["total"] for row in rows)


async def test_full_journey_and_concurrent_tick(db):
    async with person() as (client, player):
        locked = await client.post("/api/v1/production", headers=idempotency())
        assert locked.json()["detail"] == "recipe_locked"
        world = (await client.get("/api/v1/world")).json()
        starter = next(
            f["id"] for f in world["properties"]["features"] if f["properties"]["mine"]
        )
        layout = {
            "version": 0,
            "objects": [{"id": "wood", "asset_id": "crate", "x": 3, "y": 5}],
        }
        assert (
            await client.put(f"/api/v1/scenes/{starter}", json=layout)
        ).status_code == 200
        assert (await client.get(f"/api/v1/scenes/{starter}")).json()["objects"][0][
            "id"
        ] == "wood"
        assert (
            await client.put(f"/api/v1/scenes/{starter}", json=layout)
        ).status_code == 409
        lesson = {
            "scene_id": "hai-ninh-workshop",
            "x": 4,
            "y": 9,
            "step": 2,
            "choice": 1,
        }
        assert (
            await client.post(
                "/api/v1/career/lesson", json=lesson, headers=idempotency()
            )
        ).status_code == 409
        for step in range(1, 9):
            key = idempotency()
            lesson.update(step=step, choice=(step - 1) % 2)
            learned = await client.post(
                "/api/v1/career/lesson", json=lesson, headers=key
            )
            assert learned.status_code == 200, learned.text
            if step == 8:
                replay = await client.post(
                    "/api/v1/career/lesson", json=lesson, headers=key
                )
                assert replay.json() == learned.json()
        assert (await client.post("/api/v1/production", headers=idempotency())).json()[
            "detail"
        ] == "insufficient_stock"
        assert (
            await client.post(
                "/api/v1/inventory/materials",
                json={"quantity": 2},
                headers=idempotency(),
            )
        ).status_code == 200
        response = await client.post("/api/v1/production", headers=idempotency())
        assert response.status_code == 200, response.text
        batch = response.json()
        finish_path = "/api/v1/production/" + batch["id"] + "/finish"
        finish = {key: batch[key] for key in ("heat", "minutes")}
        assert (
            await client.post(finish_path, json=finish, headers=idempotency())
        ).json()["detail"] == "batch_not_ready"
        async with db() as session, session.begin():
            await query(
                session,
                "UPDATE batches SET ready_at=now() WHERE id=:id",
                id=UUID(batch["id"]),
            )
        claims = await asyncio.gather(
            *(
                client.post(finish_path, json=finish, headers=idempotency())
                for _ in range(2)
            )
        )
        assert sorted(result.status_code for result in claims) == [200, 409]
        shop = {
            "name": "Khoai ven biển",
            "property_id": starter,
            "price": 300,
            "is_open": True,
        }
        assert (await client.put("/api/v1/business", json=shop)).status_code == 200
        assert (await client.post("/api/v1/economy/tick")).status_code == 403
        async with db() as session:
            slot = await current_slot(session)

        async def tick(at):
            async with db() as session, session.begin():
                return await run_tick(session, at)

        # Isolated synthetic tick keys, earlier than the live scheduler.
        base = slot - 120000 - int(player.hex[:6], 16)
        await tick(base)
        expensive = (await client.get("/api/v1/business")).json()["metrics"]
        assert expensive["visits"] > 0 and expensive["purchases"] == 0
        assert {"reason": "budget", "total": expensive["visits"]} in expensive[
            "reasons"
        ]
        assert (
            await client.put("/api/v1/business", json={**shop, "price": 7})
        ).is_success
        for attempt in range(1, 10):
            results = await asyncio.gather(tick(base + attempt), tick(base + attempt))
            assert sorted(result["processed"] for result in results) == [False, True]
            metrics = (await client.get("/api/v1/business")).json()["metrics"]
            if metrics["purchases"]:
                break
        assert (
            metrics["purchases"] == 1
            and metrics["revenue"] == 7
            and metrics["cogs"] == 6
        )
        assert metrics["gross"] == metrics["net"] == 1
        assert (await client.get("/api/v1/inventory")).json() == []
        assert (await client.get("/api/v1/me")).json()["balance"] == 121
        async with db() as session, session.begin():
            await query(
                session, "UPDATE shops SET is_open=false WHERE player_id=:id", id=player
            )
            count = await one(
                session,
                "SELECT count(*) AS total FROM sales WHERE player_id=:id",
                id=player,
            )
        assert count.total == 1


async def test_reviewed_gis_import_has_provenance_and_rejects_overlap(db):
    from app.modules.world.import_gis import Dataset, import_dataset

    feature = {
        "type": "Feature",
        "properties": {
            "id": "reviewed-" + token_hex(5),
            "location_id": "hai-ninh",
            "label": "Fixture import",
            "layer": "property",
            "classification": "commercial",
            "rent": 15,
        },
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [106.90, 17.31],
                    [106.91, 17.31],
                    [106.91, 17.32],
                    [106.90, 17.32],
                    [106.90, 17.31],
                ]
            ],
        },
    }
    dataset = Dataset.model_validate(
        {"type": "FeatureCollection", "features": [feature]}
    )
    async with db() as session, session.begin():
        await import_dataset(session, dataset, "test fixture")
        await import_dataset(session, dataset, "test fixture")
        row = await one(
            session,
            "SELECT ST_SRID(shape) AS srid FROM properties WHERE id=:id",
            id=feature["properties"]["id"],
        )
        assert row.srid == 4326
        await query(
            session,
            "DELETE FROM properties WHERE id=:id",
            id=feature["properties"]["id"],
        )
    feature["geometry"]["coordinates"] = [
        [
            [106.723, 17.308],
            [106.728, 17.308],
            [106.728, 17.31],
            [106.723, 17.31],
            [106.723, 17.308],
        ]
    ]
    overlap = Dataset.model_validate(
        {"type": "FeatureCollection", "features": [feature]}
    )
    async with db() as session, session.begin():
        with pytest.raises(ValueError, match="overlap"):
            await import_dataset(session, overlap, "test fixture")


async def test_optional_ai_community_and_payment_permissions(db, monkeypatch):
    from io import BytesIO

    from PIL import Image
    from pydantic import SecretStr

    config = settings()
    for feature in (
        "ai_scene_enabled",
        "community_enabled",
        "market_enabled",
        "payment_enabled",
    ):
        monkeypatch.setattr(config, feature, True)
    monkeypatch.setattr(
        config,
        "payment_webhook_secret",
        SecretStr("a local test webhook secret long enough"),
    )
    async with person() as (owner, player), person() as (moderator, reviewer):
        plots = (await owner.get("/api/v1/world")).json()["properties"]["features"]
        starter = next(f["id"] for f in plots if f["properties"]["mine"])
        async with db() as session, session.begin():
            await query(
                session, "UPDATE players SET role='admin' WHERE id=:id", id=reviewer
            )
            await query(session, "INSERT INTO careers VALUES (:id,1,8)", id=player)
        shop = {
            "name": "Cửa hàng kiểm thử",
            "property_id": starter,
            "price": 12,
            "is_open": True,
        }
        assert (await owner.put("/api/v1/business", json=shop)).is_success

        image = BytesIO()
        Image.new("RGB", (12, 12), "green").save(image, format="PNG")
        created = await owner.post(
            "/api/v1/ai-scenes?consent=true",
            content=image.getvalue(),
            headers={"Content-Type": "image/png"},
        )
        assert created.status_code == 201, created.text
        identifier = created.json()["id"]
        path = "/api/v1/ai-scenes/" + identifier
        assert (await moderator.get(path)).status_code == 404
        invalid = {
            "version": 1,
            "objects": [{"id": "crate", "asset_id": "unknown", "x": 5, "y": 6}],
        }
        assert (await owner.put(path, json=invalid)).status_code == 422
        draft_edit = {
            "version": 1,
            "objects": [{"id": "crate", "asset_id": "crate", "x": 5, "y": 6}],
        }
        edited = await owner.put(path, json=draft_edit)
        assert edited.is_success and edited.json()["version"] == 2
        assert (await owner.post(path + "/submit")).is_success
        review = "/api/v1/ai-scenes/moderation/" + identifier
        assert (
            await owner.post(review, json={"approve": True, "version": 1})
        ).status_code == 403
        result = await moderator.post(review, json={"approve": True, "version": 2})
        assert result.is_success, result.text
        applied = await owner.post(
            path + "/apply", json={"property_id": starter, "version": 0}
        )
        assert applied.status_code == 200, applied.text

        assert (await owner.post("/api/v1/community/share")).is_success
        assert (await owner.post("/api/v1/community/fair/join")).status_code == 404
        assert (await moderator.get("/api/v1/community")).json() == []
        listing_path = "/api/v1/community/moderation/" + str(player)
        revision = (await moderator.get("/api/v1/community/moderation")).json()[
            "listings"
        ][0]["updated_at"]
        decision = {"state": "approved", "expected_updated_at": revision}
        assert (await owner.post(listing_path, json=decision)).status_code == 403
        assert (await moderator.post(listing_path, json=decision)).is_success
        for _ in range(2):
            assert (
                await moderator.post(f"/api/v1/community/visit/{player}")
            ).is_success
        assert (await moderator.get("/api/v1/community")).json()[0]["human_visits"] == 1
        for _ in range(2):
            assert (await owner.post("/api/v1/community/fair/join")).is_success
        fair = (await moderator.get("/api/v1/community/fair")).json()
        assert len(fair["entries"]) == 1
        assert fair["entries"][0]["human_visits"] == 1
        assert (await owner.post(f"/api/v1/community/friends/{reviewer}")).is_success
        assert not (await moderator.get("/api/v1/community/friends")).json()[0][
            "accepted"
        ]
        assert (await moderator.post(f"/api/v1/community/friends/{player}")).is_success
        assert (await owner.get("/api/v1/community/friends")).json()[0]["accepted"]
        assert (await owner.get("/api/v1/business")).json()["metrics"]["visits"] == 0
        assert (
            await moderator.post(
                f"/api/v1/community/reports/{player}",
                json={"reason": "Test report fixture"},
            )
        ).is_success
        assert (await moderator.post(listing_path, json={"state": "hidden"})).is_success
        assert (await moderator.get("/api/v1/community")).json() == []

        claim = await owner.post(
            "/api/v1/brands",
            json={
                "brand": "Demo",
                "address": "Fixture address",
                "proof": "Private test evidence",
                "consent": True,
            },
        )
        assert claim.status_code == 201, claim.text
        assert "Private test evidence" not in (await owner.get("/api/v1/brands")).text
        assert (await owner.get("/api/v1/brands/moderation")).status_code == 403
        assert (
            "Private test evidence"
            in (await moderator.get("/api/v1/brands/moderation")).text
        )

        campaign = await owner.post(
            "/api/v1/market/campaigns", json={"amount": 30}, headers=idempotency()
        )
        assert campaign.json()["today_xu"] == 30, campaign.text
        second = await owner.post(
            "/api/v1/market/campaigns", json={"amount": 1}, headers=idempotency()
        )
        assert second.json()["detail"] == "marketing_limit"
        async with db() as session, session.begin():
            slot = await current_slot(session) - 1000 - int(player.hex[:6], 16)
            assert (await run_tick(session, slot))["processed"]
            policy = await one(
                session, "SELECT policy FROM ticks WHERE slot=:slot", slot=slot
            )
            assert policy.policy["version"] == "market-v1"
            assert sum(policy.policy["weights"].values()) == 100
            state = await one(
                session,
                "SELECT raw_price,demand FROM market_snapshots WHERE slot=:slot",
                slot=slot,
            )
            assert 2 <= state.raw_price <= 5 and 0.75 <= state.demand <= 1.25
        order = await owner.post(
            "/api/v1/payments/orders",
            json={"sku": "demo-pack", "demo_consent": True},
            headers=idempotency(),
        )
        assert order.status_code == 201, order.text
        confirmation = (
            "/api/v1/payments/reconciliation/" + order.json()["id"] + "/simulate"
        )
        assert (await owner.post(confirmation)).status_code == 403
        confirmed = await asyncio.gather(
            moderator.post(confirmation), moderator.post(confirmation)
        )
        assert sorted(result.json()["replayed"] for result in confirmed) == [
            False,
            True,
        ]
        assert (await owner.get("/api/v1/me")).json()["balance"] == 100
        async with db() as session, session.begin():
            await query(
                session, "UPDATE shops SET is_open=false WHERE player_id=:id", id=player
            )


async def test_worker_replay_uses_original_slot(db, monkeypatch):
    from app.workers import celery_app

    job = uuid4()
    async with db() as session:
        slot = await current_slot(session)
    original = slot - 100000000 - int(job.hex[:6], 16)

    async def assigned(session):
        return original

    async def redelivered(session):
        return original + settings().simulation_tick_seconds

    monkeypatch.setattr(celery_app, "current_slot", assigned)

    async def work():
        async with db() as session, session.begin():
            return await celery_app.run_job(session, job)

    first, duplicate = await asyncio.gather(work(), work())
    assert {first["processed"], duplicate["processed"]} == {True, False}
    monkeypatch.setattr(celery_app, "current_slot", redelivered)
    assert await work() == {"slot": original, "processed": False}
    async with db() as session:
        actual = await one(session, "SELECT slot FROM tick_jobs WHERE id=:id", id=job)
    assert actual.slot == original
