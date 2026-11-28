from datetime import timedelta
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo

from app.core.config import settings
from app.core.errors import reject
from app.core.treasure_policy import TreasurePolicy
from app.database.session import many, one, query
from app.modules.community.router import PUBLIC, visit_scene
from app.modules.treasure.distribution import Strategy, rewards
from app.modules.wallet.service import post

GAME_ZONE = ZoneInfo("Asia/Ho_Chi_Minh")
SOURCE = "treasure_chest"

STORES = f"""
    FROM storefronts f JOIN shops s USING(player_id)
    JOIN properties p ON p.id=s.property_id
    LEFT JOIN brand_claims b ON b.player_id=s.player_id AND b.venue_property_id=s.property_id
        AND b.state='approved' AND b.registry_key IS NOT NULL
    WHERE {PUBLIC}
"""


async def current_policy(db) -> tuple[int, TreasurePolicy]:
    row = await one(db, "SELECT version,policy FROM treasure_policy")
    return (
        (row.version, TreasurePolicy.model_validate(row.policy))
        if row
        else (0, settings().treasure_policy())
    )


async def stores(
    db, player: UUID, location: str | None, available_only: bool, after: UUID | None
):
    _, policy = await current_policy(db)
    return await many(
        db,
        f"""
        WITH public_stores AS (
            SELECT s.player_id AS shop_id, p.location_id, f.listing->>'name' AS name,
                ST_X(ST_PointOnSurface(p.shape)) AS lng, ST_Y(ST_PointOnSurface(p.shape)) AS lat
            {STORES}
            AND (CAST(:location AS text) IS NULL OR p.location_id=:location)
            AND (CAST(:after AS uuid) IS NULL OR s.player_id>:after)
        )
        SELECT s.*, CASE WHEN c.resets_at>now() THEN c.max_claims-c.opened ELSE :max_claims END AS remaining_claims,
            CASE WHEN c.resets_at>now() THEN c.resets_at END AS resets_at,
            COALESCE(c.resets_at>now() AND mine.player_id IS NOT NULL,false) AS claimed,
            s.shop_id=:player AS own_store
        FROM public_stores s LEFT JOIN LATERAL (
            SELECT id,opened,max_claims,resets_at FROM treasure_chests
            WHERE shop_id=s.shop_id ORDER BY starts_at DESC LIMIT 1
        ) c ON true LEFT JOIN treasure_chest_claims mine
            ON mine.chest_id=c.id AND mine.player_id=:player
        WHERE NOT :available_only OR (
            s.shop_id<>:player AND (c.id IS NULL OR c.resets_at<=now() OR (c.opened<c.max_claims AND mine.player_id IS NULL))
        )
        ORDER BY s.shop_id LIMIT 50
    """,
        location=location,
        player=player,
        available_only=available_only,
        max_claims=policy.max_claims,
        after=after,
    )


async def public_store(db, shop_id: UUID):
    store = await one(
        db,
        f"""
        SELECT s.property_id,f.listing,p.location_id,b.registry_key IS NOT NULL AS verified,
            CASE WHEN b.publish_address THEN b.address END AS address,
            CASE WHEN b.publish_address THEN ST_X(b.venue) END AS venue_lng,
            CASE WHEN b.publish_address THEN ST_Y(b.venue) END AS venue_lat,
            b.brand
        {STORES} AND s.player_id=:shop FOR SHARE OF s,f
    """,
        shop=shop_id,
    )
    if not store:
        raise reject("listing_not_found", 404)
    return store


async def current_chest(db, shop_id: UUID):
    # Callers that mutate player state already hold the player lock.
    await query(
        db,
        "SELECT pg_advisory_xact_lock(hashtextextended(CAST(:key AS text),0))",
        key=f"treasure:{shop_id}",
    )
    store = await public_store(db, shop_id)
    now = (await one(db, "SELECT clock_timestamp() AS time")).time
    chest = await one(
        db,
        """
        SELECT * FROM treasure_chests WHERE shop_id=:shop ORDER BY starts_at DESC LIMIT 1 FOR UPDATE
    """,
        shop=shop_id,
    )
    if chest and chest.resets_at > now:
        return chest, store, now

    version, policy = await current_policy(db)
    period = timedelta(hours=policy.reset_hours)
    starts = (
        now
        if not chest
        else chest.resets_at + ((now - chest.resets_at) // period) * period
    )
    strategy = (
        Strategy.EQUAL_DISTRIBUTION if store.verified else Strategy.RANDOM_DISTRIBUTION
    )
    created = await one(
        db,
        """
        INSERT INTO treasure_chests(id,shop_id,starts_at,resets_at,strategy,policy_version,total_coins,coins_remaining,max_claims)
        VALUES (:id,:shop,:starts,:resets,:strategy,:version,:amount,:amount,:slots) RETURNING *
    """,
        id=uuid4(),
        shop=shop_id,
        starts=starts,
        resets=starts + period,
        strategy=strategy.value,
        version=version,
        amount=policy.total_coins,
        slots=policy.max_claims,
    )
    await query(
        db,
        """
        INSERT INTO treasure_chest_rewards(chest_id,position,amount)
        SELECT :id,ordinal,amount FROM unnest(CAST(:rewards AS integer[])) WITH ORDINALITY AS r(amount,ordinal)
    """,
        id=created.id,
        rewards=rewards(strategy, policy),
    )
    return created, store, now


async def player_state(db, chest, player: UUID, property_id: str):
    return await one(
        db,
        """
        SELECT EXISTS(SELECT 1 FROM treasure_visits WHERE chest_id=:chest AND player_id=:player
            AND property_id=:property) AS visited,
            (SELECT r.amount FROM treasure_chest_claims c
             JOIN treasure_chest_rewards r USING(chest_id,position)
             WHERE c.chest_id=:chest AND c.player_id=:player) AS amount
    """,
        chest=chest.id,
        player=player,
        property=property_id,
    )


def visible_store(store):
    data = {"name": store.listing["name"], "location_id": store.location_id}
    if store.verified and settings().brand_publication_enabled:
        data["verified_business"] = {
            "name": store.brand,
            "address": store.address,
            "lng": store.venue_lng,
            "lat": store.venue_lat,
        }
    return data


def visible_chest(chest, store, shop_id: UUID, player: UUID, state, now):
    return {
        "id": str(chest.id),
        "shop_id": str(shop_id),
        "starts_at": chest.starts_at.isoformat(),
        "resets_at": chest.resets_at.isoformat(),
        "server_time": now.isoformat(),
        "remaining_claims": chest.max_claims - chest.opened,
        "max_claims": chest.max_claims,
        "active": chest.opened < chest.max_claims,
        "claimed": state.amount is not None,
        "reward": state.amount,
        "visited": state.visited,
        "own_store": shop_id == player,
        **visible_store(store),
    }


async def status(db, shop_id: UUID, player: UUID):
    chest, store, now = await current_chest(db, shop_id)
    state = await player_state(db, chest, player, store.property_id)
    return visible_chest(chest, store, shop_id, player, state, now)


async def enter(db, shop_id: UUID, player: UUID):
    chest, store, now = await current_chest(db, shop_id)
    scene = await visit_scene(db, shop_id, player, store.listing)
    await query(
        db,
        """
        INSERT INTO treasure_visits(chest_id,player_id,property_id) VALUES (:chest,:player,:property)
        ON CONFLICT(chest_id,player_id) DO UPDATE SET property_id=excluded.property_id
    """,
        chest=chest.id,
        player=player,
        property=store.property_id,
    )
    state = await player_state(db, chest, player, store.property_id)
    return {**scene, "chest": visible_chest(chest, store, shop_id, player, state, now)}


async def claim(
    db, player: UUID, shop_id: UUID, chest_id: UUID, policy: TreasurePolicy
):
    chest, store, now = await current_chest(db, shop_id)
    if chest.id != chest_id:
        raise reject("treasure_cycle_changed")
    if player == shop_id:
        raise reject("treasure_own_store", 403)
    state = await player_state(db, chest, player, store.property_id)
    if state.amount is not None:
        raise reject("treasure_already_claimed")
    if not state.visited:
        raise reject("treasure_visit_required", 403)
    if chest.opened >= chest.max_claims:
        raise reject("treasure_exhausted")
    day = now.astimezone(GAME_ZONE).date()
    daily = await one(
        db,
        """
        SELECT COUNT(*) AS n FROM treasure_chest_claims WHERE player_id=:player AND game_day=:day
    """,
        player=player,
        day=day,
    )
    if daily.n >= policy.max_daily_claims_per_user:
        raise reject("treasure_daily_limit", 429)
    position = chest.opened + 1
    reward = await one(
        db,
        "SELECT amount FROM treasure_chest_rewards WHERE chest_id=:chest AND position=:slot",
        chest=chest.id,
        slot=position,
    )
    amount = reward.amount
    if amount:
        minted = await one(
            db,
            """
            INSERT INTO treasure_daily_mint(game_day,coins)
            SELECT :day,CAST(:amount AS bigint) WHERE CAST(:amount AS bigint)<=:cap
            ON CONFLICT(game_day) DO UPDATE SET coins=treasure_daily_mint.coins+excluded.coins
            WHERE treasure_daily_mint.coins+excluded.coins<=:cap RETURNING coins
        """,
            day=day,
            amount=amount,
            cap=policy.global_daily_coins,
        )
        if not minted:
            raise reject("treasure_global_limit", 429)
    await query(
        db,
        """
        INSERT INTO treasure_chest_claims(chest_id,player_id,position,store_name,game_day,claimed_at)
        VALUES (:chest,:player,:slot,:name,:day,:time)
    """,
        chest=chest.id,
        player=player,
        slot=position,
        name=store.listing["name"],
        day=day,
        time=now,
    )
    await query(
        db,
        """
        UPDATE treasure_chests SET opened=opened+1,coins_remaining=coins_remaining-:amount WHERE id=:chest
    """,
        amount=amount,
        chest=chest.id,
    )
    if amount:
        await post(db, player, amount, SOURCE, str(chest.id))
    return {
        "chest_id": str(chest.id),
        "amount": amount,
        "remaining_claims": chest.max_claims - position,
        "resets_at": chest.resets_at.isoformat(),
    }
