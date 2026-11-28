import asyncio
import os
from uuid import UUID

import pytest
from test_integration import idempotency, person

from app.core.config import settings
from app.core.errors import reject
from app.core.treasure_policy import TreasurePolicy
from app.database.session import one, query
from app.modules.treasure import service
from app.modules.treasure.distribution import Strategy
from app.modules.world.scene import HOME

pytestmark = pytest.mark.skipif(
    os.getenv("VDKY_INTEGRATION") != "1",
    reason="requires disposable PostgreSQL/PostGIS DB",
)
pytest_plugins = ("test_integration",)
BASE = "/api/v1/treasure"


async def prepare_shop(db, shop, admin=False):
    async with db() as session, session.begin():
        lease = await one(
            session,
            "SELECT property_id FROM leases WHERE player_id=:shop AND is_starter",
            shop=shop,
        )
        await query(session, "INSERT INTO careers VALUES (:shop,1,8)", shop=shop)
        await query(
            session,
            """
            INSERT INTO shops(player_id,property_id,name,price,is_open) VALUES (:shop,:plot,'Khoai hội chợ',20,true)
        """,
            shop=shop,
            plot=lease.property_id,
        )
        await query(
            session,
            """
            INSERT INTO storefronts(player_id,state,listing)
            VALUES (:shop,'approved',jsonb_build_object('name','Khoai hội chợ','property_id',CAST(:plot AS text),
                'layout',CAST(:layout AS jsonb)))
        """,
            shop=shop,
            plot=lease.property_id,
            layout=HOME.model_dump_json(),
        )
        if admin:
            await query(
                session, "UPDATE players SET role='admin' WHERE id=:id", id=shop
            )


@pytest.fixture
async def shop_fixture(db):
    shops = []

    async def create(shop, admin=False):
        shops.append(shop)
        await prepare_shop(db, shop, admin=admin)

    try:
        yield create
    finally:
        async with db() as session, session.begin():
            await query(
                session,
                "UPDATE shops SET is_open=false WHERE player_id=ANY(CAST(:shops AS uuid[]))",
                shops=shops,
            )


def policy_stub(monkeypatch, policy):
    async def fixed(db):
        return 0, policy

    monkeypatch.setattr(service, "current_policy", fixed)


async def enter(client, path):
    response = await client.post(path + "/visit")
    assert response.is_success, response.text
    return response.json()["chest"]


async def open_chest(client, path, chest, headers=None):
    return await client.post(
        path + "/open", json={"chest_id": chest["id"]}, headers=headers or idempotency()
    )


async def expire(db, chest):
    async with db() as session, session.begin():
        await query(
            session,
            """
            UPDATE treasure_chests SET starts_at=clock_timestamp()-interval '2 hours',
                resets_at=clock_timestamp()-interval '1 second' WHERE id=:id
        """,
            id=UUID(chest["id"]),
        )


async def test_open_zero_rollback_last_slot_and_economy_regression(
    db, monkeypatch, shop_fixture
):
    policy_stub(
        monkeypatch, TreasurePolicy(total_coins=5, max_claims=2, random_max_reward=5)
    )
    monkeypatch.setattr(service, "rewards", lambda strategy, policy: [0, 5])
    async with (
        person("127.41.0.1") as (host, host_id),
        person("127.41.0.2") as (alice, alice_id),
        person("127.41.0.3") as (bob, bob_id),
        person("127.41.0.4") as (carol, carol_id),
    ):
        await shop_fixture(host_id)
        path = f"{BASE}/shops/{host_id}"
        metrics = (await host.get("/api/v1/business")).json()["metrics"]
        listing = await alice.get(BASE + "/shops", params={"location_id": "hai-ninh"})
        assert any(row["shop_id"] == str(host_id) for row in listing.json())
        detail = (await alice.get(path)).json()
        assert (await open_chest(alice, path, detail)).status_code == 403
        forged = await alice.post(
            path + "/open",
            json={"chest_id": detail["id"], "amount": 10000},
            headers=idempotency(),
        )
        assert forged.status_code == 422
        host_view = await enter(host, path)
        assert (await open_chest(host, path, host_view)).json()[
            "detail"
        ] == "treasure_own_store"
        first = await enter(alice, path)
        assert "strategy" not in first and "coins_remaining" not in first
        key = idempotency()
        pair = await asyncio.gather(
            open_chest(alice, path, first, key), open_chest(alice, path, first, key)
        )
        assert all(row.is_success and row.json() == pair[0].json() for row in pair)
        assert pair[0].json()["amount"] == 0
        assert (await open_chest(alice, path, first)).json()[
            "detail"
        ] == "treasure_already_claimed"
        assert (await alice.get("/api/v1/me")).json()["balance"] == 100
        assert (await alice.get(BASE + "/history")).json()[0]["amount"] == 0

        bob_view, carol_view = await enter(bob, path), await enter(carol, path)
        original_post = service.post

        async def failed_wallet(*args):
            raise reject("forced_wallet_failure", 503)

        monkeypatch.setattr(service, "post", failed_wallet)
        retry = idempotency()
        assert (await open_chest(bob, path, bob_view, retry)).status_code == 503
        async with db() as session:
            left = await one(
                session,
                "SELECT opened,coins_remaining FROM treasure_chests WHERE id=:id",
                id=UUID(first["id"]),
            )
            assert (left.opened, left.coins_remaining) == (1, 5)
        assert (await bob.get(BASE + "/history")).json() == []
        monkeypatch.setattr(service, "post", original_post)
        final = await asyncio.gather(
            open_chest(bob, path, bob_view, retry), open_chest(carol, path, carol_view)
        )
        assert sorted(item.status_code for item in final) == [200, 409]
        assert (
            next(item for item in final if not item.is_success).json()["detail"]
            == "treasure_exhausted"
        )
        assert next(item for item in final if item.is_success).json()["amount"] == 5
        async with db() as session:
            row = await one(
                session,
                """
                SELECT opened,coins_remaining,(SELECT COUNT(*) FROM ledger WHERE source='treasure_chest'
                    AND reference=:ref AND player_id IN (:alice,:bob,:carol)) AS credits
                FROM treasure_chests WHERE id=:id
            """,
                id=UUID(first["id"]),
                ref=first["id"],
                alice=alice_id,
                bob=bob_id,
                carol=carol_id,
            )
            assert (row.opened, row.coins_remaining, row.credits) == (2, 0, 1)
        assert sorted(
            [
                (await bob.get("/api/v1/me")).json()["balance"],
                (await carol.get("/api/v1/me")).json()["balance"],
            ]
        ) == [100, 105]
        assert (await host.get("/api/v1/business")).json()["metrics"] == metrics
        assert (await host.get("/api/v1/me")).json()["balance"] == 100


async def test_verified_policy_rollover_privacy_and_duplicate_venue(
    db, monkeypatch, shop_fixture
):
    monkeypatch.setattr(settings(), "community_enabled", True)
    monkeypatch.setattr(settings(), "brand_publication_enabled", False)
    policy_stub(
        monkeypatch,
        TreasurePolicy(
            total_coins=103,
            max_claims=20,
            random_max_reward=10,
            max_daily_claims_per_user=1,
        ),
    )
    async with (
        person("127.42.0.1") as (host, host_id),
        person("127.42.0.2") as (admin, admin_id),
        person("127.42.0.3") as (guest, guest_id),
    ):
        await shop_fixture(host_id)
        await shop_fixture(admin_id, admin=True)
        path = f"{BASE}/shops/{host_id}"
        old = await enter(guest, path)
        async with db() as session:
            info = await one(
                session,
                "SELECT strategy FROM treasure_chests WHERE id=:id",
                id=UUID(old["id"]),
            )
            assert info.strategy == Strategy.RANDOM_DISTRIBUTION
        body = {
            "brand": "Cơ sở dùng cho kiểm thử",
            "address": "Địa chỉ mẫu 12",
            "proof": "Bằng chứng chỉ cho quản trị viên",
            "consent": True,
            "venue": {"lng": 106.72, "lat": 17.31, "publish_address": True},
        }
        proof = await host.post("/api/v1/brands", json=body)
        assert proof.status_code == 201, proof.text
        review = "/api/v1/brands/moderation/" + proof.json()["id"]
        decision = {"approve": True, "registry_key": "TEST-" + host_id.hex[:16]}
        assert (await host.post(review, json=decision)).status_code == 403
        assert (await admin.post(review, json={"approve": True})).status_code == 422
        result = await admin.post(review, json=decision)
        assert result.is_success, result.text
        other = await admin.post("/api/v1/brands", json=body)
        duplicate = await admin.post(
            "/api/v1/brands/moderation/" + other.json()["id"],
            json={
                "approve": True,
                "registry_key": decision["registry_key"].replace("-", " "),
            },
        )
        assert duplicate.json()["detail"] == "verified_venue_exists"
        detail = (await guest.get(path)).json()
        assert detail["id"] == old["id"] and "verified_business" not in detail
        async with db() as session:
            unchanged = await one(
                session,
                "SELECT strategy FROM treasure_chests WHERE id=:id",
                id=UUID(old["id"]),
            )
            assert unchanged.strategy == Strategy.RANDOM_DISTRIBUTION
        monkeypatch.setattr(settings(), "brand_publication_enabled", True)
        published = (await guest.get(path)).json()["verified_business"]
        assert published["address"] == body["address"] and "proof" not in published
        await expire(db, old)
        assert (await open_chest(guest, path, old)).json()[
            "detail"
        ] == "treasure_cycle_changed"
        new = await enter(guest, path)
        assert new["id"] != old["id"]
        async with db() as session:
            row = await one(
                session,
                """
                SELECT strategy,total_coins,(SELECT array_agg(amount ORDER BY amount)
                  FROM treasure_chest_rewards WHERE chest_id=t.id) AS amounts
                FROM treasure_chests t WHERE id=:id
            """,
                id=UUID(new["id"]),
            )
            assert row.strategy == Strategy.EQUAL_DISTRIBUTION
            assert row.total_coins == 103 and row.amounts == [5] * 17 + [6] * 3
        outcome = await open_chest(guest, path, new)
        assert outcome.is_success and outcome.json()["amount"] in (5, 6)
        await expire(db, new)
        next_view = await enter(guest, path)
        assert (await open_chest(guest, path, next_view)).json()[
            "detail"
        ] == "treasure_daily_limit"
        assert (await admin.delete(review)).status_code == 204
        assert "verified_business" not in (await guest.get(path)).json()
        async with db() as session:
            usage = await one(
                session,
                "SELECT COUNT(*) AS n FROM treasure_chest_claims WHERE player_id=:id",
                id=guest_id,
            )
            assert usage.n == 1


async def test_admin_policy_global_mint_cap_and_rate_limit(db, shop_fixture):
    async with (
        person("127.43.0.1") as (admin, admin_id),
        person("127.43.0.2") as (alice, alice_id),
        person("127.43.0.3") as (bob, bob_id),
    ):
        await shop_fixture(admin_id, admin=True)
        path = f"{BASE}/shops/{admin_id}"
        config_path = BASE + "/admin/config"
        metrics_path = BASE + "/admin/metrics"
        assert (await alice.get(config_path)).status_code == 403
        assert (await bob.put(config_path, json={})).status_code == 403
        before = (await admin.get(metrics_path)).json()["minted_coins"]
        config = TreasurePolicy(
            total_coins=6,
            max_claims=2,
            random_min_reward=3,
            random_max_reward=3,
            global_daily_coins=before + 3,
            requests_per_minute=1,
        ).model_dump()
        assert (
            await admin.put(config_path, json={**config, "total_coins": 2})
        ).status_code == 422
        async with db() as session, session.begin():
            previous = await one(session, "SELECT version,policy FROM treasure_policy")
        try:
            version = (await admin.put(config_path, json=config)).json()["version"]
            assert (await admin.get(config_path)).json() == {
                "version": version,
                "policy": config,
            }
            first, second = await enter(alice, path), await enter(bob, path)
            assert (await open_chest(alice, path, first)).json()["amount"] == 3
            assert (await open_chest(alice, path, first)).json()[
                "detail"
            ] == "rate_limited"
            assert (await open_chest(bob, path, second)).json()[
                "detail"
            ] == "treasure_global_limit"
            assert (await bob.get(BASE + "/history")).json() == []
            assert (await bob.get(path)).json()["remaining_claims"] == 1
            assert (await admin.get(metrics_path)).json()["minted_coins"] == before + 3

            updated = {
                **config,
                "total_coins": 12,
                "max_claims": 4,
                "requests_per_minute": 12,
                "global_daily_coins": before + 6,
            }
            assert (await admin.put(config_path, json=updated)).json()[
                "version"
            ] > version
            retry = await open_chest(bob, path, second)
            assert retry.is_success and retry.json()["amount"] == 3
            async with db() as session:
                row = await one(
                    session,
                    "SELECT opened,coins_remaining,policy_version FROM treasure_chests WHERE id=:id",
                    id=UUID(second["id"]),
                )
                assert (row.opened, row.coins_remaining, row.policy_version) == (
                    2,
                    0,
                    version,
                )
                assert (
                    await one(
                        session,
                        "SELECT balance FROM wallet WHERE player_id=:id",
                        id=alice_id,
                    )
                ).balance == 103
                assert (
                    await one(
                        session,
                        "SELECT balance FROM wallet WHERE player_id=:id",
                        id=bob_id,
                    )
                ).balance == 103
        finally:
            async with db() as session, session.begin():
                if previous:
                    import json

                    await query(
                        session,
                        "UPDATE treasure_policy SET version=:version,policy=CAST(:policy AS jsonb)",
                        version=previous.version,
                        policy=json.dumps(previous.policy),
                    )
                else:
                    await query(session, "DELETE FROM treasure_policy")
