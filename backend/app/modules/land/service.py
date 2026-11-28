from uuid import UUID, uuid4

from app.core.errors import reject
from app.database.session import one, query
from app.modules.wallet.service import post
from app.modules.world.seed import LOCATION

LEASE_DAYS = 7
EXTRA_LIMIT = 3


async def grant_starter(db, player: UUID):
    await query(db, "SELECT id FROM players WHERE id=:id FOR UPDATE", id=player)
    existing = await one(
        db,
        "SELECT property_id FROM leases WHERE player_id=:id AND is_starter",
        id=player,
    )
    if existing:
        return existing.property_id
    await query(db, "SELECT pg_advisory_xact_lock_shared(47011)")
    index = (await query(db, "SELECT nextval('starter_plot_number')")).scalar_one()
    property_id = f"starter-{index}"
    x = 106.66 + (index % 1000) * 0.00003
    y = 17.265 + (index // 1000) * 0.00003
    await query(
        db,
        """
        INSERT INTO properties VALUES (:id,:location,'starter','Đất khởi nghiệp',0,true,'fixture-v1',
            ST_MakeEnvelope(:x,:y,:right,:top,4326))
    """,
        id=property_id,
        location=LOCATION,
        x=x,
        y=y,
        right=x + 0.00002,
        top=y + 0.00002,
    )
    await query(
        db,
        "INSERT INTO leases(id,player_id,property_id,is_starter) VALUES (:id,:player,:plot,true)",
        id=uuid4(),
        player=player,
        plot=property_id,
    )
    return property_id


async def apply_lease(db, player: UUID, plot: str, reference: str, renew: bool):
    # Caller holds the requesting player row. Slot locking serializes competing lease requests.
    await query(db, "SELECT pg_advisory_xact_lock_shared(47011)")
    property_row = await one(
        db,
        """
        SELECT p.rent, p.kind, p.approved,
        EXISTS (SELECT 1 FROM protected_areas a WHERE ST_Intersects(a.shape,p.shape)) AS overlaps
        FROM properties p WHERE p.id=:plot FOR UPDATE OF p
    """,
        plot=plot,
    )
    if (
        not property_row
        or not property_row.approved
        or property_row.overlaps
        or property_row.rent < 1
        or property_row.kind in ("starter", "pending")
    ):
        raise reject("land_forbidden")
    await query(
        db,
        """
        UPDATE leases SET ended_at=now() WHERE property_id=:plot AND ended_at IS NULL AND expires_at<=now()
    """,
        plot=plot,
    )
    lease = await one(
        db,
        "SELECT id,player_id FROM leases WHERE property_id=:plot AND ended_at IS NULL",
        plot=plot,
    )
    period = f"interval '{LEASE_DAYS} days'"
    if renew:
        if not lease or lease.player_id != player:
            raise reject("lease_not_found", 404)
        await post(db, player, -property_row.rent, "lease_renew", reference)
        result = await one(
            db,
            f"UPDATE leases SET expires_at=expires_at+{period} WHERE id=:id RETURNING expires_at",
            id=lease.id,
        )
    else:
        if lease:
            raise reject("land_unavailable")
        count = (
            await query(
                db,
                """
            SELECT count(*) FROM leases WHERE player_id=:player AND ended_at IS NULL AND expires_at>now()
        """,
                player=player,
            )
        ).scalar_one()
        if count >= EXTRA_LIMIT:
            raise reject("lease_limit")
        await post(db, player, -property_row.rent, "lease", reference)
        result = await one(
            db,
            f"""
            INSERT INTO leases(id,player_id,property_id,expires_at) VALUES (:id,:player,:plot,now()+{period})
            RETURNING expires_at
        """,
            id=uuid4(),
            player=player,
            plot=plot,
        )
    return {"property_id": plot, "expires_at": result.expires_at.isoformat()}


async def expire_leases(db):
    await query(
        db,
        "UPDATE leases SET ended_at=now() WHERE ended_at IS NULL AND expires_at<=now()",
    )
