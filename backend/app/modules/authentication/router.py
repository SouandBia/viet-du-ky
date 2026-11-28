import hashlib
from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe
from uuid import UUID, uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import APIRouter, Request, Response
from pydantic import BaseModel, ConfigDict, Field, SecretStr
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.dependencies import Db
from app.core.errors import reject
from app.core.rate_limit import limit_minute
from app.database.session import one, query
from app.modules.land.service import grant_starter
from app.modules.wallet.service import post

router = APIRouter(prefix="/auth", tags=["Tài khoản"])
hasher = PasswordHasher()
fake_hash = hasher.hash(token_urlsafe(32))
COOKIE = "vdky_refresh"
COOKIE_PATH = "/api/v1/auth"


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    username: str = Field(pattern=r"^[a-z0-9_]{3,32}$")
    password: SecretStr = Field(min_length=12, max_length=128)


class Registration(Credentials):
    display_name: str = Field(min_length=2, max_length=48)


def digest(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def guard_origin(request: Request):
    if request.headers.get("origin") not in settings().origins:
        raise reject("invalid_origin", 403)


async def rate_limit(request: Request, scope: str, limit: int):
    host = request.client.host if request.client else "unknown"
    await limit_minute(
        f"vdky:auth:{scope}:{digest(host)}", limit, "auth_temporarily_unavailable"
    )


def issue(response: Response, player: UUID, sid: UUID, refresh: str):
    config = settings()
    response.set_cookie(
        COOKIE,
        refresh,
        max_age=config.jwt_refresh_token_days * 86400,
        httponly=True,
        secure=config.cookie_secure,
        samesite="strict",
        path=COOKIE_PATH,
    )
    response.headers["Cache-Control"] = "no-store"
    return {
        "access_token": jwt.encode(
            {
                "sub": str(player),
                "sid": str(sid),
                "aud": "vietduky",
                "exp": datetime.now(timezone.utc)
                + timedelta(minutes=config.jwt_access_token_minutes),
            },
            config.jwt_secret_key.get_secret_value(),
            algorithm="HS256",
        )
    }


async def start_session(db, response: Response, player: UUID):
    refresh, sid = token_urlsafe(48), uuid4()
    await query(
        db,
        """
        INSERT INTO sessions(id,player_id,token_hash,expires_at) VALUES (:id,:player,:hash,:expiry)
    """,
        id=sid,
        player=player,
        hash=digest(refresh),
        expiry=datetime.now(timezone.utc)
        + timedelta(days=settings().jwt_refresh_token_days),
    )
    return issue(response, player, sid, refresh)


@router.post("/register", status_code=201)
async def register(body: Registration, request: Request, response: Response, db: Db):
    guard_origin(request)
    await rate_limit(request, "register", 6)
    hashed = await run_in_threadpool(hasher.hash, body.password.get_secret_value())
    player = uuid4()
    inserted = await one(
        db,
        """
        INSERT INTO players(id,username,password_hash,display_name) VALUES (:id,:username,:hash,:name)
        ON CONFLICT (username) DO NOTHING RETURNING id
    """,
        id=player,
        username=body.username,
        hash=hashed,
        name=body.display_name,
    )
    if not inserted:
        raise reject("username_taken")
    await query(db, "INSERT INTO wallet(player_id) VALUES (:id)", id=player)
    await grant_starter(db, player)
    await post(db, player, 100, "onboarding", "v1")
    return await start_session(db, response, player)


@router.post("/login")
async def login(body: Credentials, request: Request, response: Response, db: Db):
    guard_origin(request)
    await rate_limit(request, "login", 12)
    user = await one(
        db,
        "SELECT id,password_hash FROM players WHERE username=:username",
        username=body.username,
    )
    try:
        await run_in_threadpool(
            hasher.verify,
            user.password_hash if user else fake_hash,
            body.password.get_secret_value(),
        )
    except VerificationError:
        raise reject("invalid_credentials", 401) from None
    if not user:
        raise reject("invalid_credentials", 401)
    return await start_session(db, response, user.id)


@router.post("/refresh")
async def refresh(request: Request, response: Response, db: Db):
    guard_origin(request)
    await rate_limit(request, "refresh", 60)
    old = request.cookies.get(COOKIE)
    if not old:
        raise reject("session_required", 401)
    token = token_urlsafe(48)
    changed = await one(
        db,
        """
        UPDATE sessions SET token_hash=:token WHERE token_hash=:old AND revoked_at IS NULL AND expires_at>now()
        RETURNING id,player_id
    """,
        token=digest(token),
        old=digest(old),
    )
    if not changed:
        raise reject("session_required", 401)
    return issue(response, changed.player_id, changed.id, token)


@router.post("/logout", status_code=204)
async def logout(request: Request, response: Response, db: Db):
    guard_origin(request)
    token = request.cookies.get(COOKIE)
    if token:
        await query(
            db,
            "UPDATE sessions SET revoked_at=now() WHERE token_hash=:token AND revoked_at IS NULL",
            token=digest(token),
        )
    response.delete_cookie(
        COOKIE,
        path=COOKIE_PATH,
        httponly=True,
        secure=settings().cookie_secure,
        samesite="strict",
    )
