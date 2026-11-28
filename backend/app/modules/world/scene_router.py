from fastapi import APIRouter
from pydantic import Field

from app.core.dependencies import Db, Player
from app.core.errors import reject
from app.database.session import one, query
from app.modules.player.commands import lock_player
from app.modules.world.scene import HOME, WORKSHOP, Layout
from app.modules.world.seed import SCENE

router = APIRouter(tags=["Không gian"])


class SceneSave(Layout):
    version: int = Field(ge=0, le=2**31 - 2)


async def owned_property(db, player, plot: str):
    row = await one(
        db,
        """
        SELECT l.id,p.location_id FROM leases l JOIN properties p ON p.id=l.property_id
        WHERE l.player_id=:player AND l.property_id=:plot AND l.ended_at IS NULL AND (l.is_starter OR l.expires_at>now())
    """,
        player=player,
        plot=plot,
    )
    if not row:
        raise reject("property_not_found", 404)
    return row


@router.get("/scenes/{scene_id}")
async def load_scene(scene_id: str, db: Db, player: Player):
    if scene_id == SCENE:
        return WORKSHOP.render(scene_id, 0)
    await owned_property(db, player.id, scene_id)
    row = await one(
        db,
        """
        SELECT version,scene FROM layouts WHERE property_id=:plot AND player_id=:player
    """,
        plot=scene_id,
        player=player.id,
    )
    return (
        Layout.model_validate(row.scene).render(scene_id, row.version)
        if row
        else HOME.render(scene_id, 0)
    )


@router.put("/scenes/{scene_id}")
async def save_scene(scene_id: str, body: SceneSave, db: Db, player: Player):
    return await persist_layout(db, player.id, scene_id, body)


async def persist_layout(db, player_id, scene_id: str, body: SceneSave):
    await lock_player(db, player_id)
    await owned_property(db, player_id, scene_id)
    row = await one(
        db,
        "SELECT version FROM layouts WHERE property_id=:plot AND player_id=:player",
        plot=scene_id,
        player=player_id,
    )
    current = row.version if row else 0
    if current != body.version:
        raise reject("scene_version_conflict")
    layout = Layout.model_validate(body.model_dump(exclude={"version"}))
    if any(obj.asset_id == "mentor" for obj in layout.objects):
        raise reject("asset_forbidden")
    await query(
        db,
        """
        INSERT INTO layouts(property_id,player_id,version,scene) VALUES (:plot,:player,:version,CAST(:layout AS jsonb))
        ON CONFLICT(property_id,player_id) DO UPDATE SET version=excluded.version,scene=excluded.scene,updated_at=now()
    """,
        plot=scene_id,
        player=player_id,
        version=current + 1,
        layout=layout.model_dump_json(),
    )
    return layout.render(scene_id, current + 1)
