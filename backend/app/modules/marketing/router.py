from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from app.core.config import settings
from app.core.dependencies import Db, Key, Player
from app.core.errors import reject
from app.database.session import one, query
from app.modules.market.service import current
from app.modules.player.commands import command
from app.modules.wallet.service import post
from app.modules.world.seed import LOCATION

router = APIRouter(prefix="/market", tags=["Thị trường"])


class Campaign(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    amount: int = Field(ge=1, le=30)


@router.get("")
async def market(db: Db, player: Player):
    result = await current(db, LOCATION)
    return {
        "enabled": settings().market_enabled,
        "market": dict(result) if result else None,
        "raw_price": result.raw_price if result else 3,
    }


@router.post("/campaigns")
async def campaign(body: Campaign, db: Db, player: Player, key: Key):
    if not settings().market_enabled:
        raise reject("feature_disabled", 404)

    async def launch():
        date = await one(
            db, "SELECT (now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date AS day"
        )
        shop = await one(
            db,
            """
            SELECT s.player_id FROM shops s JOIN leases l USING(player_id,property_id)
            WHERE s.player_id=:player AND s.is_open AND l.ended_at IS NULL AND (l.is_starter OR l.expires_at>now())
        """,
            player=player.id,
        )
        if not shop:
            raise reject("shop_closed")
        spent = await one(
            db,
            """
            SELECT COALESCE(sum(amount),0) AS total FROM campaigns WHERE player_id=:player AND game_day=:day
        """,
            player=player.id,
            day=date.day,
        )
        if spent.total + body.amount > 30:
            raise reject("marketing_limit")
        await post(db, player.id, -body.amount, "marketing", str(key))
        await query(
            db,
            "INSERT INTO campaigns VALUES (:key,:player,:day,:amount)",
            key=key,
            player=player.id,
            day=date.day,
            amount=body.amount,
        )
        return {"today_xu": spent.total + body.amount}

    return await command(db, player.id, "marketing", key, body.model_dump(), launch)
