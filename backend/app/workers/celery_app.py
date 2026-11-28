import asyncio
from uuid import UUID

from celery import Celery
from sqlalchemy.exc import OperationalError

from app.core.config import settings
from app.database.session import one, query, sessions
from app.modules.economy.tick import current_slot, run_tick

config = settings()
celery = Celery(
    "vietduky",
    broker=config.celery_broker_url.get_secret_value(),
    backend=config.celery_result_backend.get_secret_value(),
)
celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    task_ignore_result=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    beat_schedule={
        "simulation": {
            "task": "economy.tick",
            "schedule": config.simulation_tick_seconds,
        }
    },
)


async def run_job(db, identifier: UUID):
    slot = await current_slot(db)
    await query(
        db,
        "INSERT INTO tick_jobs(id,slot) VALUES (:id,:slot) ON CONFLICT DO NOTHING",
        id=identifier,
        slot=slot,
    )
    remembered = await one(db, "SELECT slot FROM tick_jobs WHERE id=:id", id=identifier)
    return await run_tick(db, remembered.slot)


async def simulate(identifier: UUID):
    try:
        async with sessions()() as session, session.begin():
            return await run_job(session, identifier)
    finally:
        await sessions().kw["bind"].dispose()


@celery.task(
    name="economy.tick",
    bind=True,
    autoretry_for=(OperationalError,),
    retry_backoff=True,
    max_retries=3,
)
def tick(self):
    return asyncio.run(simulate(UUID(self.request.id)))
