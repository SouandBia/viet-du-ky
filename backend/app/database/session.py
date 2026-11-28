from collections.abc import AsyncIterator
from functools import lru_cache

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings


@lru_cache
def sessions():
    engine = create_async_engine(
        settings().db_url, pool_pre_ping=True, hide_parameters=True
    )
    return async_sessionmaker(engine, expire_on_commit=False)


async def database() -> AsyncIterator[AsyncSession]:
    async with sessions()() as session, session.begin():
        yield session


async def query(session: AsyncSession, sql: str, **parameters):
    return await session.execute(text(sql), parameters)


async def one(session: AsyncSession, sql: str, **parameters):
    return (await query(session, sql, **parameters)).mappings().one_or_none()


async def many(session: AsyncSession, sql: str, **parameters):
    return [dict(row) for row in (await query(session, sql, **parameters)).mappings()]
