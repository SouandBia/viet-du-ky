import json
from random import Random
from uuid import UUID

from app.core.config import settings
from app.database.session import many, one, query
from app.modules.ai_scene.service import expire_images
from app.modules.customer.allocation import Store, allocate, performance_score
from app.modules.customer.generator import generate, stable_seed
from app.modules.customer.purchase_decision import Offer, decide
from app.modules.customer.retention import attendance, satisfaction
from app.modules.inventory.service import consume
from app.modules.land.service import expire_leases
from app.modules.market.service import update_market
from app.modules.production.service import PRODUCT
from app.modules.wallet.service import post

POLICY_VERSION = "mvp-v1"


async def current_slot(db):
    row = await one(db, "SELECT floor(extract(epoch FROM now()))::bigint AS seconds")
    interval = settings().simulation_tick_seconds
    return row.seconds // interval * interval


async def run_tick(db, slot: int):
    config = settings()
    await query(db, "SELECT pg_advisory_xact_lock(47012)")
    seed = stable_seed(config.simulation_seed, slot)
    weights = config.allocation_weights
    if not config.market_enabled:
        weights = {
            key: value
            for key, value in weights.items()
            if key in ("uniform", "revenue")
        }
    version = "market-v1" if config.market_enabled else POLICY_VERSION
    policy = json.dumps(
        {
            "version": version,
            "weights": weights,
            "interval": config.simulation_tick_seconds,
        }
    )
    inserted = await one(
        db,
        """
        INSERT INTO ticks(slot,seed,policy,potential) VALUES (:slot,:seed,CAST(:policy AS jsonb),0)
        ON CONFLICT DO NOTHING RETURNING slot
    """,
        slot=slot,
        seed=seed,
        policy=policy,
    )
    if not inserted:
        return {"slot": slot, "processed": False}

    locked = await many(
        db,
        """
        SELECT p.id FROM players p JOIN shops s ON s.player_id=p.id WHERE s.is_open ORDER BY p.id FOR UPDATE OF p
    """,
    )
    await expire_leases(db)
    await expire_images(db)
    rows = await many(
        db,
        """
        SELECT s.player_id,s.price,s.trained_staff,p.location_id,
        COALESCE((SELECT sum(c.amount) FROM campaigns c
          WHERE c.player_id=s.player_id AND c.game_day=(now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date),0) AS marketing
        FROM shops s JOIN properties p ON p.id=s.property_id JOIN leases l
          ON l.property_id=s.property_id AND l.player_id=s.player_id
        WHERE s.is_open AND s.player_id=ANY(CAST(:players AS uuid[]))
            AND l.ended_at IS NULL AND (l.is_starter OR l.expires_at>now())
        ORDER BY s.player_id
    """,
        players=[row["id"] for row in locked],
    )
    shops = {str(row["player_id"]): row for row in rows}
    stores = []
    for row in rows:
        history = await one(
            db,
            """
            SELECT count(*) FILTER(WHERE v.arrived) AS visits,
            COALESCE(avg(v.satisfaction),50)::float/100 AS satisfaction,
            count(*) FILTER(WHERE v.arrived AND v.is_returning)::float /
                GREATEST(1,count(*) FILTER(WHERE v.arrived)) AS return_rate,
            count(s.slot) AS purchases,COALESCE(sum(s.price),0) AS revenue
            FROM npc_visits v LEFT JOIN sales s USING(slot,npc_id)
            WHERE v.player_id=:player AND v.slot>=:start
        """,
            player=row["player_id"],
            start=slot - 30 * config.simulation_tick_seconds,
        )
        score = performance_score(
            history.revenue,
            history.visits,
            history.purchases,
            history.satisfaction,
            history.return_rate,
        )
        stores.append(
            Store(
                str(row["player_id"]),
                row["location_id"],
                PRODUCT,
                score,
                max(0, 1 - row["price"] / 24),
                row["marketing"],
            )
        )

    rng, served, total = Random(seed), {key: 0 for key in shops}, 0
    regions = await many(db, "SELECT id FROM locations ORDER BY id")
    for region in regions:
        store_count = sum(store.region == region["id"] for store in stores)
        reference, demand = (
            await update_market(db, region["id"], slot, store_count)
            if config.market_enabled
            else (18, 1)
        )
        count = min(24, round((6 + 2 * store_count) * demand))
        for npc in generate(region["id"], count, rng):
            total += 1
            allocation = allocate(npc, stores, weights, rng)
            if allocation.store is None:
                await record(
                    db, slot, npc.id, None, allocation.strategy, 0, False, "unallocated"
                )
                continue
            store = allocation.store
            shop = shops[store.id]
            player = UUID(store.id)
            previous = await one(
                db,
                """
                SELECT satisfaction FROM npc_visits WHERE player_id=:player AND npc_id=:npc AND arrived
                    AND slot<:slot ORDER BY slot DESC LIMIT 1
            """,
                player=player,
                npc=npc.id,
                slot=slot,
            )
            if rng.random() >= attendance(previous.satisfaction if previous else None):
                await record(
                    db,
                    slot,
                    npc.id,
                    player,
                    allocation.strategy,
                    allocation.candidate_count,
                    False,
                    "no_show",
                    reallocated=allocation.reallocated_from,
                )
                continue
            stock = await one(
                db,
                """
                SELECT quantity,quality FROM inventory_lots
                WHERE player_id=:player AND kind=:kind AND quantity>0 ORDER BY id LIMIT 1 FOR UPDATE
            """,
                player=player,
                kind=PRODUCT,
            )
            staff = shop["trained_staff"]
            offer = Offer(
                PRODUCT,
                shop["price"],
                stock.quantity if stock else 0,
                (5 if staff else 3) - served[store.id],
                served[store.id],
                stock.quality if stock else 0,
                store.performance,
                0.85 if staff else 0.65,
                reference,
            )
            decision = decide(npc, offer, rng)
            bought = decision.reason == "purchased"
            await record(
                db,
                slot,
                npc.id,
                player,
                allocation.strategy,
                allocation.candidate_count,
                True,
                decision.reason,
                decision.probability,
                satisfaction(offer) if bought else None,
                bool(previous),
                allocation.reallocated_from,
            )
            if bought:
                reference = f"sale:{slot}:{npc.id}"
                cost, _ = await consume(db, player, PRODUCT, 1, reference)
                await post(db, player, offer.price, "npc_sale", reference)
                await query(
                    db,
                    "INSERT INTO sales VALUES (:slot,:npc,:player,:price,:cost)",
                    slot=slot,
                    npc=npc.id,
                    player=player,
                    price=offer.price,
                    cost=cost,
                )
                served[store.id] += 1
    await query(
        db, "UPDATE ticks SET potential=:count WHERE slot=:slot", count=total, slot=slot
    )
    return {"slot": slot, "processed": True}


async def record(
    db,
    slot,
    npc,
    player,
    strategy,
    count,
    arrived,
    reason,
    probability=0.0,
    score=None,
    returning=False,
    reallocated=None,
):
    await query(
        db,
        """
        INSERT INTO npc_visits VALUES (:slot,:npc,:player,:strategy,:count,:arrived,:reason,:probability,:score,:returning,:reallocation)
    """,
        slot=slot,
        npc=npc,
        player=player,
        strategy=strategy,
        count=count,
        arrived=arrived,
        reason=reason,
        probability=probability,
        score=score,
        returning=returning,
        reallocation=reallocated,
    )
