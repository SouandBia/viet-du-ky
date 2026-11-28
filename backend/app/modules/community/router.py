import json
from datetime import datetime
from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from app.core.config import settings
from app.core.dependencies import Admin, Db, Player
from app.core.errors import reject
from app.database.session import many, one, query
from app.modules.player.commands import lock_player
from app.modules.world.scene import HOME, Layout

router = APIRouter(prefix="/community", tags=["Cộng đồng"])
ACTIVE = """
    s.is_open AND EXISTS(
        SELECT 1 FROM leases l WHERE l.player_id=s.player_id AND l.property_id=s.property_id
           AND l.ended_at IS NULL AND (l.is_starter OR l.expires_at>now())
    )
"""


PUBLIC = f"f.state='approved' AND f.listing->>'property_id'=s.property_id AND {ACTIVE}"


def enabled():
    if not settings().community_enabled:
        raise reject("feature_disabled", 404)


class Report(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    reason: str = Field(min_length=8, max_length=250)


class ListingReview(BaseModel):
    model_config = ConfigDict(extra="forbid")
    state: Literal["approved", "hidden"]
    expected_updated_at: datetime | None = None


@router.get("")
async def discovery(db: Db, player: Player):
    enabled()
    return await many(
        db,
        f"""
        SELECT s.player_id,f.listing->>'name' AS name,
        (SELECT count(*) FROM human_visits h WHERE h.host=s.player_id AND h.game_day>=
         (now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date-7) AS human_visits
        FROM storefronts f JOIN shops s USING(player_id)
        WHERE {PUBLIC}
        ORDER BY human_visits DESC,s.player_id LIMIT 40
    """,
    )


@router.post("/share")
async def share(db: Db, player: Player):
    enabled()
    await lock_player(db, player.id)
    shop = await one(
        db,
        f"SELECT name,property_id FROM shops s WHERE player_id=:player AND {ACTIVE}",
        player=player.id,
    )
    if not shop:
        raise reject("shop_closed")
    row = await one(
        db,
        "SELECT scene FROM layouts WHERE player_id=:player AND property_id=:plot",
        player=player.id,
        plot=shop.property_id,
    )
    layout = Layout.model_validate(row.scene) if row else HOME
    listing = {
        "name": shop.name,
        "property_id": shop.property_id,
        "layout": layout.model_dump(),
    }
    await query(
        db,
        """
        INSERT INTO storefronts VALUES (:player,'pending',CAST(:listing AS jsonb),now())
        ON CONFLICT(player_id) DO UPDATE SET listing=excluded.listing,state='pending',updated_at=now()
    """,
        player=player.id,
        listing=json.dumps(listing, ensure_ascii=False),
    )
    return {"state": "pending"}


@router.delete("/share", status_code=204)
async def unshare(db: Db, player: Player):
    enabled()
    await query(
        db,
        "UPDATE storefronts SET state='hidden' WHERE player_id=:player",
        player=player.id,
    )


async def approved_listing(db, host):
    row = await one(
        db,
        f"""
        SELECT f.listing FROM storefronts f JOIN shops s USING(player_id)
        WHERE f.player_id=:host AND {PUBLIC}
    """,
        host=host,
    )
    if not row:
        raise reject("listing_not_found", 404)
    return row.listing


@router.post("/visit/{host}")
async def visit(host: UUID, db: Db, player: Player):
    enabled()
    return await visit_scene(db, host, player.id, await approved_listing(db, host))


async def visit_scene(db, host: UUID, visitor: UUID, listing: dict):
    if visitor != host:
        await query(
            db,
            """
            INSERT INTO human_visits VALUES (:host,:visitor,(now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date)
            ON CONFLICT DO NOTHING
        """,
            host=host,
            visitor=visitor,
        )
    return {
        "name": listing["name"],
        "scene": Layout.model_validate(listing["layout"]).render(str(host), 0),
    }


@router.post("/reports/{host}", status_code=201)
async def report(host: UUID, body: Report, db: Db, player: Player):
    enabled()
    if host == player.id:
        raise reject("report_self", 422)
    await approved_listing(db, host)
    row = await one(
        db,
        """
        INSERT INTO community_reports(id,reporter,host,reason) VALUES (:id,:reporter,:host,:reason)
        ON CONFLICT DO NOTHING RETURNING id
    """,
        id=uuid4(),
        reporter=player.id,
        host=host,
        reason=body.reason,
    )
    if not row:
        raise reject("report_exists")
    return {"id": row.id}


@router.get("/moderation")
async def queue(db: Db, admin: Admin):
    enabled()
    return {
        "listings": await many(
            db,
            "SELECT player_id,listing,updated_at FROM storefronts WHERE state='pending' LIMIT 50",
        ),
        "reports": await many(
            db,
            """
            SELECT id,host,reason,created_at FROM community_reports WHERE state='open' LIMIT 50
        """,
        ),
    }


@router.post("/moderation/{host}")
async def moderate(host: UUID, body: ListingReview, db: Db, admin: Admin):
    enabled()
    updated = await one(
        db,
        """
        UPDATE storefronts SET state=:state,updated_at=now()
        WHERE player_id=:host AND (:state='hidden' OR (state='pending' AND updated_at=:expected))
        RETURNING player_id
    """,
        state=body.state,
        host=host,
        expected=body.expected_updated_at,
    )
    if not updated:
        raise reject("listing_not_found", 404)
    if body.state == "hidden":
        await query(
            db,
            "UPDATE community_reports SET state='resolved' WHERE host=:host",
            host=host,
        )
    await query(
        db,
        """
        INSERT INTO moderation_audit(admin_id,item_id,item_type,decision) VALUES (:admin,:host,'store',:state)
    """,
        admin=admin.id,
        host=host,
        state=body.state,
    )
    return body


@router.get("/friends")
async def friends(db: Db, player: Player):
    enabled()
    return await many(
        db,
        """
        SELECT p.id,p.display_name,f.accepted,f.from_id=:player AS requested_by_me
        FROM friendships f JOIN players p ON p.id=CASE WHEN f.lower_id=:player THEN f.upper_id ELSE f.lower_id END
        WHERE :player IN (f.lower_id,f.upper_id) LIMIT 100
    """,
        player=player.id,
    )


@router.post("/friends/{target}")
async def friend(target: UUID, db: Db, player: Player):
    enabled()
    if not await one(
        db,
        "SELECT id FROM players WHERE id=:id AND id<>:player",
        id=target,
        player=player.id,
    ):
        raise reject("player_not_found", 404)
    low, high = sorted((player.id, target))
    await query(
        db,
        """
        INSERT INTO friendships VALUES (:low,:high,:player,false)
        ON CONFLICT(lower_id,upper_id) DO UPDATE SET accepted=true WHERE friendships.from_id<>excluded.from_id
    """,
        low=low,
        high=high,
        player=player.id,
    )
    return {"ok": True}


@router.delete("/friends/{target}", status_code=204)
async def unfriend(target: UUID, db: Db, player: Player):
    enabled()
    low, high = sorted((player.id, target))
    await query(
        db,
        "DELETE FROM friendships WHERE lower_id=:low AND upper_id=:high",
        low=low,
        high=high,
    )
