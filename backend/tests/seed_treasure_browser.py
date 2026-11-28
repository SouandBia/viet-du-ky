"""Create two disposable storefront fixtures for the Playwright treasure journey."""

import asyncio
from secrets import token_urlsafe
from uuid import UUID

from argon2 import PasswordHasher

from app.core.config import settings
from app.database.session import query, sessions
from app.modules.land.service import grant_starter
from app.modules.world.scene import HOME

HOSTS = (
    (
        "00000000-0000-4000-8000-000000000041",
        "treasure_demo_shop",
        "Quầy khoai thử nghiệm",
        False,
    ),
    (
        "00000000-0000-4000-8000-000000000042",
        "treasure_demo_venue",
        "Quầy khoai địa điểm mẫu",
        True,
    ),
)


async def main():
    if settings().app_env != "test":
        raise SystemExit(
            "This fixture requires APP_ENV=test and a disposable database."
        )
    digest = PasswordHasher().hash(token_urlsafe(32))
    try:
        async with sessions()() as db, db.begin():
            for identifier, username, name, verified in HOSTS:
                shop = UUID(identifier)
                await query(
                    db,
                    """
                    INSERT INTO players(id,username,display_name,password_hash)
                    VALUES (:shop,:username,:name,:password) ON CONFLICT (id) DO NOTHING
                """,
                    shop=shop,
                    username=username,
                    name=name,
                    password=digest,
                )
                plot = await grant_starter(db, shop)
                await query(
                    db,
                    "INSERT INTO wallet(player_id) VALUES (:shop) ON CONFLICT DO NOTHING",
                    shop=shop,
                )
                await query(
                    db,
                    """
                    INSERT INTO shops(player_id,property_id,name,price,is_open) VALUES (:shop,:plot,:name,20,true)
                    ON CONFLICT (player_id) DO UPDATE SET is_open=true
                """,
                    shop=shop,
                    plot=plot,
                    name=name,
                )
                await query(
                    db,
                    """
                    INSERT INTO storefronts(player_id,state,listing)
                    VALUES (:shop,'approved',jsonb_build_object('name',CAST(:name AS text),'property_id',CAST(:plot AS text),
                        'layout',CAST(:layout AS jsonb))) ON CONFLICT (player_id) DO NOTHING
                """,
                    shop=shop,
                    plot=plot,
                    name=name,
                    layout=HOME.model_dump_json(),
                )
                if verified:
                    await query(
                        db,
                        """
                        INSERT INTO brand_claims(id,player_id,brand,address,proof,state,venue,venue_property_id,registry_key,publish_address)
                        VALUES (:shop,:shop,:name,'Địa chỉ fixture Hải Ninh','','approved',
                             ST_SetSRID(ST_MakePoint(106.72,17.31),4326),:plot,'PLAYWRIGHTFIXTURE42',true)
                        ON CONFLICT (id) DO NOTHING
                    """,
                        shop=shop,
                        name=name,
                        plot=plot,
                    )
    finally:
        await sessions().kw["bind"].dispose()


if __name__ == "__main__":
    asyncio.run(main())
