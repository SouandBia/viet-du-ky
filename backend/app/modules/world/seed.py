import asyncio

from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import query, sessions

LOCATION = "hai-ninh"
SCENE = "hai-ninh-workshop"


async def seed(session: AsyncSession):
    await query(session, "SELECT pg_advisory_xact_lock(47011)")
    await query(
        session,
        """
        INSERT INTO locations VALUES ('hai-ninh','Hải Ninh','hai-ninh-workshop',ST_SetSRID(ST_MakePoint(106.72,17.31),4326),'fixture-v1')
        ON CONFLICT (id) DO NOTHING
    """,
    )
    await query(
        session,
        """
        INSERT INTO protected_areas
        SELECT 'public-market','hai-ninh','Chợ công cộng (demo)','fixture-v1',ST_MakeEnvelope(106.723,17.308,106.729,17.311,4326)
        ON CONFLICT (id) DO NOTHING
    """,
    )
    await query(
        session,
        """
        INSERT INTO properties (id,location_id,kind,label,rent,approved,source,shape) VALUES
        ('shops-east','hai-ninh','commercial','Quầy ven đường',25,true,'fixture-v1',ST_MakeEnvelope(106.732,17.311,106.736,17.314,4326)),
        ('workshop-north','hai-ninh','production','Xưởng phía bắc',30,true,'fixture-v1',ST_MakeEnvelope(106.722,17.317,106.727,17.32,4326)),
        ('review-field','hai-ninh','pending','Đất chờ duyệt',25,false,'fixture-v1',ST_MakeEnvelope(106.71,17.314,106.714,17.317,4326)),
        ('protected-demo','hai-ninh','commercial','Lô chồng vùng công cộng',25,true,'fixture-v1',ST_MakeEnvelope(106.726,17.307,106.727,17.31,4326))
        ON CONFLICT (id) DO NOTHING
    """,
    )


async def main():
    async with sessions()() as session, session.begin():
        await seed(session)
    await sessions().kw["bind"].dispose()


if __name__ == "__main__":
    asyncio.run(main())
