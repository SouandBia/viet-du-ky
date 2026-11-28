from uuid import UUID

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from app.core.dependencies import Db, Key, Player
from app.core.errors import reject
from app.modules.career.lessons import LESSONS, complete, lesson_cards, progress
from app.modules.inventory.service import snapshot
from app.modules.player.commands import command
from app.modules.production.service import buy, finish, pending, recover, start
from app.modules.world.scene import neighbors
from app.modules.world.seed import SCENE

router = APIRouter(tags=["Học nghề và sản xuất"])


class Intent(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Lesson(Intent):
    scene_id: str
    x: int
    y: int
    step: int = Field(ge=1, le=len(LESSONS))
    choice: int = Field(ge=0, le=1)


class Order(Intent):
    quantity: int = Field(ge=1, le=30)


class Finish(Intent):
    heat: int = Field(ge=25, le=90)
    minutes: int = Field(ge=1, le=20)


@router.get("/career")
async def career(db: Db, player: Player):
    step = await progress(db, player.id)
    batch = await pending(db, player.id)
    return {
        "step": step,
        "xp": step * 10,
        "unlocked": step == len(LESSONS),
        "lessons": lesson_cards(),
        "batch": dict(batch) if batch else None,
    }


@router.post("/career/lesson")
async def lesson(body: Lesson, db: Db, player: Player, key: Key):
    if body.scene_id != SCENE or (body.x, body.y) not in neighbors(4, 8):
        raise reject("mentor_out_of_reach", 422)
    return await command(
        db,
        player.id,
        "lesson",
        key,
        body.model_dump(),
        lambda: complete(db, player.id, body.step, body.choice),
    )


@router.get("/inventory")
async def inventory(db: Db, player: Player):
    return await snapshot(db, player.id)


@router.post("/inventory/materials")
async def materials(body: Order, db: Db, player: Player, key: Key):
    return await command(
        db,
        player.id,
        "materials",
        key,
        body.model_dump(),
        lambda: buy(db, player.id, body.quantity, str(key)),
    )


@router.post("/inventory/recover")
async def recover_stock(db: Db, player: Player, key: Key):
    return await command(
        db, player.id, "recover", key, {}, lambda: recover(db, player.id)
    )


@router.post("/production")
async def create_batch(db: Db, player: Player, key: Key):
    return await command(
        db, player.id, "production", key, {}, lambda: start(db, player.id)
    )


@router.post("/production/{batch}/finish")
async def finish_batch(batch: UUID, body: Finish, db: Db, player: Player, key: Key):
    return await command(
        db,
        player.id,
        "finish",
        key,
        {"batch": str(batch), **body.model_dump()},
        lambda: finish(db, player.id, batch, body.heat, body.minutes),
    )
