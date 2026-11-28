import argparse
import asyncio

from app.database.session import one, sessions


async def grant(username: str):
    try:
        async with sessions()() as db, db.begin():
            user = await one(
                db,
                "UPDATE players SET role='admin' WHERE username=:user RETURNING id",
                user=username,
            )
            if not user:
                raise SystemExit("Username does not exist.")
    finally:
        await sessions().kw["bind"].dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Grant moderator status in a local fixture database."
    )
    parser.add_argument("username")
    asyncio.run(grant(parser.parse_args().username))
