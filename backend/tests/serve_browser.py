"""Run a local browser test API with a loopback Redis test double on Windows."""

import asyncio
from contextlib import asynccontextmanager
from threading import Thread

import uvicorn
from fakeredis import TcpFakeServer

from app.database.session import sessions
from app.main import app
from app.modules.economy.tick import current_slot, run_tick


async def worker():
    while True:
        async with sessions()() as db, db.begin():
            await run_tick(db, await current_slot(db))
        await asyncio.sleep(1)


@asynccontextmanager
async def lifespan(application):
    simulation = asyncio.create_task(worker())
    try:
        yield
    finally:
        simulation.cancel()
        await asyncio.gather(simulation, return_exceptions=True)
        await sessions().kw["bind"].dispose()


if __name__ == "__main__":
    redis = TcpFakeServer(("127.0.0.1", 56379))
    Thread(target=redis.serve_forever, daemon=True).start()
    app.router.lifespan_context = lifespan
    try:
        uvicorn.run(app, host="127.0.0.1", port=8000, access_log=False)
    finally:
        redis.shutdown()
        redis.server_close()
