"""Exercise two independent Celery workers with a loopback Redis test double."""

import asyncio
import os
import subprocess
import sys
from contextlib import ExitStack
from pathlib import Path
from threading import Thread
from time import monotonic, sleep
from uuid import uuid4

from fakeredis import TcpFakeServer


def wait_for(paths, expected, workers):
    deadline = monotonic() + 30
    while monotonic() < deadline:
        logs = [path.read_text(encoding="utf-8", errors="replace") for path in paths]
        if all(expected in output for output in logs):
            return logs
        if any(worker.poll() is not None for worker in workers):
            break
        sleep(0.2)
    fragments = "\n".join(
        path.read_text(encoding="utf-8", errors="replace")[-3500:] for path in paths
    )
    raise AssertionError(f"Workers did not reach '{expected}'.\n{fragments}")


async def assigned_slot(identifier):
    from app.database.session import one, sessions

    try:
        async with sessions()() as db:
            return await one(
                db, "SELECT slot FROM tick_jobs WHERE id=:id", id=identifier
            )
    finally:
        await sessions().kw["bind"].dispose()


def main():
    if os.getenv("APP_ENV") != "test":
        raise SystemExit("Requires APP_ENV=test and a disposable database.")
    port = int(os.getenv("VDKY_WORKER_REDIS_PORT", "56381"))
    redis = TcpFakeServer(("127.0.0.1", port))
    redis.daemon_threads = True
    redis.block_on_close = False
    Thread(target=redis.serve_forever, daemon=True).start()
    os.environ["CELERY_BROKER_URL"] = f"redis://127.0.0.1:{port}/1"
    os.environ["CELERY_RESULT_BACKEND"] = f"redis://127.0.0.1:{port}/2"
    from app.workers.celery_app import celery

    job = uuid4()
    queues = [f"smoke{job.hex[:8]}{index}" for index in range(2)]
    workspace = Path(__file__).resolve().parents[2]
    cache = workspace / ".cache"
    scratch = cache / f"worker-smoke-{job.hex[:12]}"
    scratch.mkdir(parents=True)
    workers = []
    try:
        with ExitStack() as resources:
            paths = [scratch / (queue + ".log") for queue in queues]
            try:
                for queue, path in zip(queues, paths):
                    log = resources.enter_context(path.open("w", encoding="utf-8"))
                    workers.append(
                        subprocess.Popen(
                            [
                                sys.executable,
                                "-m",
                                "celery",
                                "-A",
                                "app.workers.celery_app:celery",
                                "worker",
                                "--pool=solo",
                                "--hostname",
                                queue + "@%h",
                                "--queues",
                                queue,
                                "--without-gossip",
                                "--without-mingle",
                                "--loglevel=INFO",
                            ],
                            stdout=log,
                            stderr=subprocess.STDOUT,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                        )
                    )
                wait_for(paths, " ready.", workers)
                for queue in queues:
                    celery.send_task("economy.tick", task_id=str(job), queue=queue)
                logs = wait_for(paths, "succeeded in", workers)
                assert sum("'processed': True" in output for output in logs) == 1, logs
                assert sum("'processed': False" in output for output in logs) == 1, logs
                assert asyncio.run(assigned_slot(job))
                print(
                    "Two workers consumed the same task ID. Exactly one PostgreSQL tick committed."
                )
            finally:
                for worker in workers:
                    if worker.poll() is None:
                        worker.terminate()
                for worker in workers:
                    worker.wait(timeout=10)
    finally:
        redis.shutdown()
        redis.server_close()


if __name__ == "__main__":
    main()
