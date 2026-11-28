from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from app.core.dependencies import Db, Key, Player
from app.core.errors import reject
from app.database.session import many, one, query
from app.modules.career.lessons import LESSONS, progress
from app.modules.player.commands import command, lock_player
from app.modules.wallet.service import post
from app.modules.world.scene_router import owned_property

router = APIRouter(prefix="/business", tags=["Kinh doanh"])


class ShopUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)
    name: str = Field(min_length=2, max_length=48)
    property_id: str = Field(pattern=r"^[a-z0-9-]{1,64}$")
    price: int = Field(ge=1, le=300)
    is_open: bool


@router.put("")
async def edit_shop(body: ShopUpdate, db: Db, player: Player):
    await lock_player(db, player.id)
    if await progress(db, player.id) < len(LESSONS):
        raise reject("recipe_locked")
    await owned_property(db, player.id, body.property_id)
    await query(
        db,
        """
        INSERT INTO shops(player_id,property_id,name,price,is_open) VALUES (:player,:property_id,:name,:price,:is_open)
        ON CONFLICT(player_id) DO UPDATE SET property_id=excluded.property_id,name=excluded.name,
            price=excluded.price,is_open=excluded.is_open
    """,
        player=player.id,
        **body.model_dump(),
    )
    return body


@router.post("/hire")
async def hire(db: Db, player: Player, key: Key):
    async def train():
        row = await one(
            db, "SELECT trained_staff FROM shops WHERE player_id=:id", id=player.id
        )
        if not row or row.trained_staff:
            raise reject("hire_unavailable")
        await post(db, player.id, -20, "staff", str(key))
        await query(
            db, "UPDATE shops SET trained_staff=true WHERE player_id=:id", id=player.id
        )
        return {"capacity": 5}

    return await command(db, player.id, "hire", key, {}, train)


@router.get("")
async def dashboard(db: Db, player: Player):
    shop = await one(
        db,
        """
        SELECT property_id,name,price,is_open,trained_staff,registered_at,
        EXISTS(SELECT 1 FROM leases l WHERE l.property_id=s.property_id AND l.player_id=s.player_id
          AND l.ended_at IS NULL AND (l.is_starter OR l.expires_at>now())) AS active_property
        FROM shops s WHERE player_id=:id
    """,
        id=player.id,
    )
    visitors = await one(
        db,
        """
        SELECT count(*) AS potential,count(*) FILTER (WHERE arrived) AS visits,
        count(*) FILTER (WHERE arrived AND is_returning) AS repeated,
        COALESCE(avg(satisfaction),0)::float AS satisfaction FROM npc_visits WHERE player_id=:id
    """,
        id=player.id,
    )
    sales = await one(
        db,
        """
        SELECT count(*) AS purchases,COALESCE(sum(price),0) AS revenue,COALESCE(sum(cogs),0) AS cogs
        FROM sales WHERE player_id=:id
    """,
        id=player.id,
    )
    costs = await one(
        db,
        """
        SELECT -COALESCE(sum(amount) FILTER(WHERE source='materials'),0)::bigint AS materials,
        -COALESCE(sum(amount) FILTER(WHERE source IN ('lease','lease_renew','staff','marketing')),0)::bigint AS operating,
        -COALESCE(sum(amount) FILTER(WHERE source='marketing'),0)::bigint AS marketing
        FROM ledger WHERE player_id=:id
    """,
        id=player.id,
    )
    breakdown = await many(
        db,
        """
        SELECT reason,count(*) AS total FROM npc_visits
        WHERE player_id=:id AND reason<>'purchased' AND arrived GROUP BY reason ORDER BY reason
    """,
        id=player.id,
    )
    gross = sales.revenue - sales.cogs
    return {
        "shop": dict(shop) if shop else None,
        "metrics": {
            **dict(visitors),
            **dict(sales),
            **dict(costs),
            "gross": gross,
            "net": gross - costs.operating,
            "conversion": sales.purchases / visitors.visits if visitors.visits else 0,
            "return_rate": visitors.repeated / visitors.visits
            if visitors.visits
            else 0,
            "average_order": sales.revenue / sales.purchases if sales.purchases else 0,
            "reasons": breakdown,
        },
    }
