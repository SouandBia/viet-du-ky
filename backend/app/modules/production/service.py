from random import Random
from uuid import UUID, uuid4

from app.core.errors import reject
from app.database.session import one, query
from app.modules.career.lessons import LESSONS, progress
from app.modules.inventory.service import add, consume, snapshot
from app.modules.market.service import current
from app.modules.wallet.service import post
from app.modules.world.seed import LOCATION

RAW = "sweet_potato"
PRODUCT = "khoai_gieo"
RAW_PRICE = 3
RECIPE_VERSION = 1


async def buy(db, player: UUID, quantity: int, ref: str):
    market = await current(db, LOCATION)
    price = market.raw_price if market else RAW_PRICE
    material_quality = 70 if market and market.signal["weather"] == "rain" else 75
    await post(db, player, -quantity * price, "materials", ref)
    await add(db, player, RAW, quantity, price, material_quality, f"buy:{ref}")
    return {"quantity": quantity, "cost_xu": quantity * price}


async def recover(db, player: UUID):
    wallet = await one(
        db,
        "SELECT balance,(now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date AS day FROM wallet WHERE player_id=:id",
        id=player,
    )
    if (
        wallet.balance >= RAW_PRICE * 2
        or await snapshot(db, player)
        or await pending(db, player)
    ):
        raise reject("recovery_unavailable")
    ref = f"recovery:{wallet.day}"
    if await one(
        db,
        "SELECT id FROM inventory_lots WHERE player_id=:id AND reference=:ref",
        id=player,
        ref=ref,
    ):
        raise reject("recovery_daily_limit")
    await add(db, player, RAW, 2, 0, 65, ref)
    return {"quantity": 2}


async def pending(db, player):
    return await one(
        db,
        """
        SELECT id,ready_at,heat,minutes FROM batches WHERE player_id=:player AND completed_at IS NULL
    """,
        player=player,
    )


async def start(db, player):
    if await progress(db, player) < len(LESSONS):
        raise reject("recipe_locked")
    if await pending(db, player):
        raise reject("batch_pending")
    batch = uuid4()
    cost, material_quality = await consume(db, player, RAW, 2, f"batch:{batch}")
    rng = Random(batch.int)
    heat, minutes = rng.randint(48, 72), rng.randint(6, 14)
    row = await one(
        db,
        """
        INSERT INTO batches(id,player_id,recipe_version,cost,heat,minutes,material_quality,ready_at)
        VALUES (:id,:player,:version,:cost,:heat,:minutes,:material,now()+interval '5 seconds')
        RETURNING ready_at
    """,
        id=batch,
        player=player,
        version=RECIPE_VERSION,
        cost=cost,
        heat=heat,
        minutes=minutes,
        material=material_quality,
    )
    return {
        "id": str(batch),
        "heat": heat,
        "minutes": minutes,
        "ready_at": row.ready_at.isoformat(),
    }


def quality(material: int, heat_error: int, minutes_error: int) -> int:
    return max(
        10,
        min(
            100,
            (material * 2 + 100) // 3 - abs(heat_error) * 2 - abs(minutes_error) * 4,
        ),
    )


async def finish(db, player, batch: UUID, heat: int, minutes: int):
    entry = await one(
        db,
        """
        SELECT cost,heat,minutes,material_quality,completed_at,ready_at<=now() AS ready
        FROM batches WHERE id=:id AND player_id=:player
    """,
        id=batch,
        player=player,
    )
    if not entry:
        raise reject("batch_not_found", 404)
    if entry.completed_at:
        raise reject("already_claimed")
    if not entry.ready:
        raise reject("batch_not_ready")
    score = quality(entry.material_quality, heat - entry.heat, minutes - entry.minutes)
    await query(
        db,
        "UPDATE batches SET completed_at=now(),quality=:score WHERE id=:id",
        id=batch,
        score=score,
    )
    await add(db, player, PRODUCT, 1, entry.cost, score, f"batch:{batch}")
    return {"id": str(batch), "quality": score, "quantity": 1}
