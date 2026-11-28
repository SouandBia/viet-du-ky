from dataclasses import dataclass
from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import reject
from app.database.session import database, one

Db = Annotated[AsyncSession, Depends(database, scope="function")]
Key = Annotated[UUID, Header(alias="Idempotency-Key")]
bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class Identity:
    id: UUID
    username: str
    display_name: str
    role: str
    avatar: str


async def authenticate(
    db: Db, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]
):
    if not credentials:
        raise reject("session_required", 401)
    try:
        claims = jwt.decode(
            credentials.credentials,
            settings().jwt_secret_key.get_secret_value(),
            algorithms=["HS256"],
            audience="vietduky",
            options={"require": ["exp", "sub", "sid"]},
        )
        player_id, session_id = UUID(claims["sub"]), UUID(claims["sid"])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise reject("session_required", 401) from None
    player = await one(
        db,
        """
        SELECT p.id, p.username, p.display_name, p.role, p.avatar FROM players p
        JOIN sessions s ON s.player_id=p.id
        WHERE p.id=:id AND s.id=:sid AND s.revoked_at IS NULL AND s.expires_at>now()
    """,
        id=player_id,
        sid=session_id,
    )
    if not player:
        raise reject("session_required", 401)
    return Identity(**dict(player))


Player = Annotated[Identity, Depends(authenticate)]


async def require_admin(player: Player):
    if player.role != "admin":
        raise reject("forbidden", 403)
    return player


Admin = Annotated[Identity, Depends(require_admin)]
