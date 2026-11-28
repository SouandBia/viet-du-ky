from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from app.core.dependencies import Db, Key, Player
from app.database.session import many
from app.modules.land.service import apply_lease
from app.modules.player.commands import command

router = APIRouter(tags=["Thế giới"])


class Plot(BaseModel):
    model_config = ConfigDict(extra="forbid")
    property_id: str = Field(pattern=r"^[a-z0-9-]{1,64}$")


def layer(rows: list):
    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "id": row["id"],
                "geometry": row.pop("geometry"),
                "properties": row,
            }
            for row in rows
        ],
    }


@router.get("/world")
async def world(db: Db, player: Player):
    locations = await many(
        db,
        """
        SELECT id,name,scene_id,source,ST_AsGeoJSON(position)::jsonb AS geometry FROM locations ORDER BY id
    """,
    )
    properties = await many(
        db,
        """
        SELECT p.id,p.location_id,p.kind,p.label,p.rent,p.source,
        p.approved AND NOT EXISTS(SELECT 1 FROM protected_areas a WHERE ST_Intersects(a.shape,p.shape))
            AND p.kind NOT IN ('starter','pending') AS eligible,
        l.player_id IS NOT NULL AS occupied, COALESCE(l.player_id=:player,false) AS mine,
        CASE WHEN l.player_id=:player THEN l.expires_at END AS expires_at,
        ST_AsGeoJSON(p.shape)::jsonb AS geometry
        FROM properties p LEFT JOIN leases l ON l.property_id=p.id AND l.ended_at IS NULL
            AND (l.is_starter OR l.expires_at>now())
        WHERE p.kind<>'starter' OR l.player_id=:player ORDER BY p.id
    """,
        player=player.id,
    )
    protected = await many(
        db,
        """
        SELECT id,label,location_id,source,ST_AsGeoJSON(shape)::jsonb AS geometry FROM protected_areas ORDER BY id
    """,
    )
    return {
        "locations": layer(locations),
        "properties": layer(properties),
        "protected": layer(protected),
    }


@router.post("/land/lease")
async def lease(body: Plot, db: Db, player: Player, key: Key):
    return await command(
        db,
        player.id,
        "lease",
        key,
        body.model_dump(),
        lambda: apply_lease(db, player.id, body.property_id, str(key), False),
    )


@router.post("/land/renew")
async def renew(body: Plot, db: Db, player: Player, key: Key):
    return await command(
        db,
        player.id,
        "renew",
        key,
        body.model_dump(),
        lambda: apply_lease(db, player.id, body.property_id, str(key), True),
    )
