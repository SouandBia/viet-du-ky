import json
from collections.abc import Awaitable, Callable
from typing import Any
from uuid import UUID

from app.core.errors import reject
from app.database.session import one, query


async def lock_player(db, player_id: UUID):
    await query(db, "SELECT id FROM players WHERE id=:id FOR UPDATE", id=player_id)


async def command(
    db,
    player_id: UUID,
    operation: str,
    key: UUID,
    data: dict,
    execute: Callable[[], Awaitable[dict]],
) -> dict[str, Any]:
    await lock_player(db, player_id)
    prior = await one(
        db,
        """
        SELECT input, result FROM player_commands WHERE player_id=:player AND operation=:operation AND key=:key
    """,
        player=player_id,
        operation=operation,
        key=key,
    )
    if prior is not None:
        if prior.input != data:
            raise reject("idempotency_conflict")
        return dict(prior.result)
    result = await execute()
    await query(
        db,
        """
        INSERT INTO player_commands VALUES (:player,:operation,:key,CAST(:input AS jsonb),CAST(:result AS jsonb),now())
    """,
        player=player_id,
        operation=operation,
        key=key,
        input=json.dumps(data),
        result=json.dumps(result),
    )
    return result
