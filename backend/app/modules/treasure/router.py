from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict

from app.core.config import settings
from app.core.dependencies import Admin, Db, Key, Player
from app.core.errors import reject
from app.core.rate_limit import limit_minute
from app.core.treasure_policy import TreasurePolicy
from app.database.session import many, one
from app.modules.player.commands import command, lock_player
from app.modules.treasure import service

router = APIRouter(prefix="/treasure", tags=["Rương kho báu"])


def enabled():
    if not settings().treasure_chest_enabled:
        raise reject("feature_disabled", 404)


Enabled = Annotated[None, Depends(enabled)]


class OpenChest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    chest_id: UUID


@router.get("/shops")
async def discovery(
    db: Db,
    player: Player,
    _: Enabled,
    location_id: Annotated[str | None, Query(max_length=64)] = None,
    available_only: bool = True,
    after: UUID | None = None,
):
    return await service.stores(db, player.id, location_id, available_only, after)


@router.get("/shops/{shop_id}")
async def status(shop_id: UUID, db: Db, player: Player, _: Enabled):
    return await service.status(db, shop_id, player.id)


@router.post("/shops/{shop_id}/visit")
async def visit(shop_id: UUID, db: Db, player: Player, _: Enabled):
    await lock_player(db, player.id)
    return await service.enter(db, shop_id, player.id)


@router.post("/shops/{shop_id}/open")
async def open_chest(
    shop_id: UUID, body: OpenChest, db: Db, player: Player, key: Key, _: Enabled
):
    async def execute():
        _, policy = await service.current_policy(db)
        await limit_minute(
            f"vdky:treasure:{player.id}",
            policy.requests_per_minute,
            "treasure_temporarily_unavailable",
        )
        return await service.claim(db, player.id, shop_id, body.chest_id, policy)

    return await command(
        db,
        player.id,
        "treasure_open",
        key,
        {"shop_id": str(shop_id), "chest_id": str(body.chest_id)},
        execute,
    )


@router.get("/history")
async def history(db: Db, player: Player):
    return await many(
        db,
        """
        SELECT c.chest_id,t.shop_id,c.store_name,r.amount,c.claimed_at
        FROM treasure_chest_claims c JOIN treasure_chests t ON t.id=c.chest_id
        JOIN treasure_chest_rewards r ON r.chest_id=c.chest_id AND r.position=c.position
        WHERE c.player_id=:player ORDER BY c.claimed_at DESC,c.chest_id LIMIT 100
    """,
        player=player.id,
    )


@router.get("/admin/config")
async def config(db: Db, admin: Admin):
    version, policy = await service.current_policy(db)
    return {"version": version, "policy": policy}


@router.put("/admin/config")
async def update_config(policy: TreasurePolicy, db: Db, admin: Admin):
    row = await one(
        db,
        """
        INSERT INTO treasure_policy(version,policy) VALUES (1,CAST(:policy AS jsonb))
        ON CONFLICT(singleton) DO UPDATE SET version=treasure_policy.version+1,policy=excluded.policy
        RETURNING version
    """,
        policy=policy.model_dump_json(),
    )
    return {"version": row.version, "policy": policy}


@router.get("/admin/metrics")
async def metrics(db: Db, admin: Admin):
    return await one(
        db,
        """
        WITH day AS (
            SELECT (now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date AS local_day,
                date_trunc('day',now() AT TIME ZONE 'Asia/Ho_Chi_Minh') AT TIME ZONE 'Asia/Ho_Chi_Minh' AS start
        ), totals AS (
            SELECT local_day,
                COALESCE((SELECT SUM(total_coins) FROM treasure_chests WHERE starts_at>=day.start),0) AS allocated_coins,
                COALESCE((SELECT coins FROM treasure_daily_mint WHERE game_day=day.local_day),0) AS minted_coins,
                (SELECT COUNT(*) FROM treasure_chest_claims WHERE game_day=day.local_day) AS openings,
                COALESCE((SELECT -SUM(amount) FROM ledger WHERE amount<0 AND recorded_at>=day.start),0) AS spent_coins
            FROM day
        )
        SELECT *, CASE WHEN spent_coins>0 THEN minted_coins::float/spent_coins END AS mint_to_sink_ratio FROM totals
    """,
    )
