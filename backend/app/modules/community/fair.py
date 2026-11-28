from fastapi import APIRouter

from app.core.dependencies import Db, Player
from app.database.session import many, one, query
from app.modules.community.router import ACTIVE, approved_listing, enabled
from app.modules.player.commands import lock_player

router = APIRouter(prefix="/community/fair", tags=["Hội chợ"])


async def current_week(db):
    return await one(
        db,
        """
        SELECT date_trunc('week',now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date AS start,
        date_trunc('week',now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date+6 AS finish
    """,
    )


@router.get("")
async def fair(db: Db, player: Player):
    enabled()
    dates = await current_week(db)
    rows = await many(
        db,
        f"""
        SELECT s.player_id,f.listing->>'name' AS name,
        (SELECT count(*) FROM human_visits h WHERE h.host=s.player_id AND h.game_day BETWEEN :start AND :finish)
          AS human_visits
        FROM fair_entries e JOIN storefronts f USING(player_id) JOIN shops s USING(player_id)
        WHERE e.week_start=:start AND f.state='approved' AND f.listing->>'property_id'=s.property_id AND {ACTIVE}
        ORDER BY human_visits DESC,e.entered_at,s.player_id LIMIT 40
    """,
        start=dates.start,
        finish=dates.finish,
    )
    joined = await one(
        db,
        "SELECT player_id FROM fair_entries WHERE week_start=:week AND player_id=:player",
        week=dates.start,
        player=player.id,
    )
    return {
        "title": "Hội chợ Hải Ninh",
        "starts_on": dates.start,
        "ends_on": dates.finish,
        "joined": bool(joined),
        "entries": rows,
    }


@router.post("/join")
async def join(db: Db, player: Player):
    enabled()
    await lock_player(db, player.id)
    await approved_listing(db, player.id)
    dates = await current_week(db)
    await query(
        db,
        "INSERT INTO fair_entries(week_start,player_id) VALUES (:week,:player) ON CONFLICT DO NOTHING",
        week=dates.start,
        player=player.id,
    )
    return {"joined": True, "starts_on": dates.start}


@router.delete("/join", status_code=204)
async def leave(db: Db, player: Player):
    enabled()
    await lock_player(db, player.id)
    dates = await current_week(db)
    await query(
        db,
        "DELETE FROM fair_entries WHERE week_start=:week AND player_id=:player",
        week=dates.start,
        player=player.id,
    )
