from fastapi import APIRouter

from app.core.dependencies import Admin, Db, Player
from app.database.session import one
from app.modules.economy.tick import current_slot, run_tick

router = APIRouter(prefix="/economy", tags=["Mô phỏng"])


@router.get("/status")
async def status(db: Db, player: Player):
    last = await one(db, "SELECT slot,potential FROM ticks ORDER BY slot DESC LIMIT 1")
    return {"latest": dict(last) if last else None}


@router.post("/tick")
async def tick(db: Db, admin: Admin):
    return await run_tick(db, await current_slot(db))
