from dataclasses import asdict
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from app.core.dependencies import Db, Player
from app.database.session import many, one, query

router = APIRouter(tags=["Người chơi"])


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    display_name: str = Field(min_length=2, max_length=48)
    avatar: Literal["jade", "clay", "indigo"]


@router.get("/me")
async def me(db: Db, player: Player):
    balance = await one(
        db, "SELECT balance FROM wallet WHERE player_id=:id", id=player.id
    )
    return {**asdict(player), "balance": balance.balance}


@router.put("/me")
async def profile(body: Profile, db: Db, player: Player):
    await query(
        db,
        "UPDATE players SET display_name=:name,avatar=:avatar WHERE id=:id",
        id=player.id,
        name=body.display_name,
        avatar=body.avatar,
    )
    return body


@router.get("/wallet")
async def wallet_history(db: Db, player: Player):
    return await many(
        db,
        """
        SELECT amount,source,reference,recorded_at FROM ledger WHERE player_id=:id ORDER BY id DESC LIMIT 100
    """,
        id=player.id,
    )
