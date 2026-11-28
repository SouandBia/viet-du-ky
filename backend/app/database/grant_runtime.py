import asyncio
import os
import re

from app.database.session import query, sessions


async def apply_grants():
    name = os.environ["VDKY_RUNTIME_ROLE"]
    if not re.fullmatch(r"[a-z][a-z0-9_]{2,31}", name) or name == "postgres":
        raise ValueError("VDKY_RUNTIME_ROLE must name a separate database runtime role")
    role = f'"{name}"'
    try:
        async with sessions()() as db, db.begin():
            await query(db, f"GRANT USAGE ON SCHEMA public TO {role}")
            await query(
                db,
                f"GRANT SELECT,INSERT,UPDATE,DELETE ON ALL TABLES IN SCHEMA public TO {role}",
            )
            await query(
                db, f"GRANT USAGE,SELECT ON ALL SEQUENCES IN SCHEMA public TO {role}"
            )
            await query(
                db,
                f"REVOKE UPDATE,DELETE ON ledger, inventory_movements, moderation_audit, treasure_chest_claims, treasure_chest_rewards FROM {role}",
            )
            await query(
                db,
                f"REVOKE INSERT,UPDATE,DELETE ON spatial_ref_sys, alembic_version FROM {role}",
            )
    finally:
        await sessions().kw["bind"].dispose()


if __name__ == "__main__":
    asyncio.run(apply_grants())
