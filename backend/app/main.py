import logging
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from redis.exceptions import RedisError
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.database.session import query, sessions
from app.modules.ai_scene import router as ai_scene
from app.modules.authentication import router as authentication
from app.modules.brand import router as brand
from app.modules.business import router as business
from app.modules.career import router as career
from app.modules.community import fair
from app.modules.community import router as community
from app.modules.economy import router as economy
from app.modules.marketing import router as marketing
from app.modules.payment import router as payment
from app.modules.player import router as player
from app.modules.treasure import router as treasure
from app.modules.world import router as world
from app.modules.world import scene_router

config = settings()
logger = logging.getLogger("uvicorn.error")
app = FastAPI(title="Việt Du Ký", version="0.1.0", redoc_url=None)
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key"],
)
for module in (
    authentication,
    player,
    world,
    scene_router,
    career,
    business,
    economy,
    marketing,
    ai_scene,
    brand,
    community,
    fair,
    payment,
    treasure,
):
    app.include_router(module.router, prefix="/api/v1")


@app.middleware("http")
async def request_id(request: Request, call_next):
    identifier = str(uuid4())
    limit = 3 * 1024 * 1024
    declared = request.headers.get("content-length")
    if declared and (
        not declared.isascii()
        or not declared.isdigit()
        or len(declared) > 8
        or int(declared) > limit
    ):
        response = JSONResponse({"detail": "upload_too_large"}, status_code=413)
    else:
        response = await call_next(request)
    response.headers["X-Request-ID"] = identifier
    if request.url.path not in ("/health", "/ready"):
        logger.info("request_id=%s status=%s", identifier, response.status_code)
    return response


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, error: RequestValidationError):
    return JSONResponse(
        {
            "detail": [
                {"loc": entry["loc"], "type": entry["type"]} for entry in error.errors()
            ]
        },
        status_code=422,
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/ready", response_model=None)
async def ready():
    try:
        async with sessions()() as session:
            await query(session, "SELECT version_num FROM alembic_version")
            await query(session, "SELECT postgis_lib_version()")
        async with Redis.from_url(
            config.redis_url.get_secret_value(), socket_timeout=2
        ) as redis:
            await redis.execute_command("PING")
    except (SQLAlchemyError, OSError, RedisError):
        return JSONResponse({"status": "unavailable"}, status_code=503)
    return {"status": "ready"}


@app.get("/api/v1/features")
async def features():
    return {
        "market": config.market_enabled,
        "ai_scene": config.ai_scene_enabled,
        "community": config.community_enabled,
        "payment": config.payment_enabled,
        "treasure": config.treasure_chest_enabled,
    }
