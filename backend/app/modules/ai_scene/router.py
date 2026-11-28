from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, ConfigDict, Field
from starlette.concurrency import run_in_threadpool

from app.core.config import settings
from app.core.dependencies import Admin, Db, Player
from app.core.errors import reject
from app.database.session import many, one, query
from app.modules.ai_scene.image import clean_image, read_upload
from app.modules.player.commands import lock_player
from app.modules.world.scene import Layout, SceneObject
from app.modules.world.scene_router import SceneSave, persist_layout


def enabled():
    if not settings().ai_scene_enabled:
        raise reject("feature_disabled", 404)


router = APIRouter(
    prefix="/ai-scenes", tags=["Không gian từ ảnh"], dependencies=[Depends(enabled)]
)


class Review(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    approve: bool


class SceneReview(Review):
    version: int = Field(ge=1)


def mock_vision(width: int, height: int):
    return Layout(
        objects=[
            SceneObject(id="counter", asset_id="counter", x=8, y=3),
            SceneObject(
                id="planter", asset_id="planter", x=4 if width >= height else 14, y=6
            ),
            SceneObject(id="crate", asset_id="crate", x=10, y=7),
        ]
    )


@router.post("", status_code=201)
async def create(request: Request, consent: bool, db: Db, player: Player):
    if not consent:
        raise reject("consent_required", 422)
    raw, mime = await read_upload(request)
    await lock_player(db, player.id)
    quota = await one(
        db,
        """
        INSERT INTO scene_upload_usage VALUES (:player,(now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date,1)
        ON CONFLICT(player_id,game_day) DO UPDATE SET uses=scene_upload_usage.uses+1
        WHERE scene_upload_usage.uses<5 RETURNING uses
    """,
        player=player.id,
    )
    if not quota:
        raise reject("draft_quota", 429)
    image, width, height = await run_in_threadpool(clean_image, raw, mime)
    draft, identifier = mock_vision(width, height), uuid4()
    await query(
        db,
        """
        INSERT INTO scene_drafts(id,player_id,provider,version,status,draft,image,image_expires_at)
        VALUES (:id,:player,'mock-v1',1,'draft',CAST(:draft AS jsonb),:image,now()+interval '1 day')
    """,
        id=identifier,
        player=player.id,
        draft=draft.model_dump_json(),
        image=image,
    )
    return {
        "id": identifier,
        "status": "draft",
        "scene": draft.render(str(identifier), 1),
    }


async def owned_draft(db, player, identifier):
    draft = await one(
        db,
        """
        SELECT id,status,draft,version,moderated FROM scene_drafts WHERE id=:id AND player_id=:player
    """,
        id=identifier,
        player=player,
    )
    if not draft:
        raise reject("draft_not_found", 404)
    return draft


@router.get("")
async def list_drafts(db: Db, player: Player):
    return await many(
        db,
        """
        SELECT id,status,created_at FROM scene_drafts WHERE player_id=:player ORDER BY created_at DESC LIMIT 50
    """,
        player=player.id,
    )


@router.get("/{identifier}")
async def draft_detail(identifier: UUID, db: Db, player: Player):
    draft = await owned_draft(db, player.id, identifier)
    layout = Layout.model_validate(
        draft.moderated if draft.status == "approved" else draft.draft
    )
    return {
        "id": identifier,
        "status": draft.status,
        "scene": layout.render(str(identifier), draft.version),
    }


@router.put("/{identifier}")
async def edit(identifier: UUID, body: SceneSave, db: Db, player: Player):
    await lock_player(db, player.id)
    draft = await owned_draft(db, player.id, identifier)
    if draft.version != body.version or draft.status not in ("draft", "rejected"):
        raise reject("scene_version_conflict")
    layout = Layout.model_validate(body.model_dump(exclude={"version"}))
    if any(obj.asset_id == "mentor" for obj in layout.objects):
        raise reject("asset_forbidden")
    await query(
        db,
        """
        UPDATE scene_drafts SET draft=CAST(:layout AS jsonb),version=version+1,status='draft',updated_at=now()
        WHERE id=:id
    """,
        layout=layout.model_dump_json(),
        id=identifier,
    )
    return layout.render(str(identifier), draft.version + 1)


@router.post("/{identifier}/submit")
async def submit(identifier: UUID, db: Db, player: Player):
    await lock_player(db, player.id)
    draft = await owned_draft(db, player.id, identifier)
    if draft.status != "draft":
        raise reject("draft_status")
    layout = Layout.model_validate(draft.draft)
    await query(
        db,
        """
        UPDATE scene_drafts SET status='submitted',submitted=CAST(:layout AS jsonb),updated_at=now() WHERE id=:id
    """,
        id=identifier,
        layout=layout.model_dump_json(),
    )
    return {"status": "submitted"}


@router.delete("/{identifier}", status_code=204)
async def delete(identifier: UUID, db: Db, player: Player):
    await lock_player(db, player.id)
    await owned_draft(db, player.id, identifier)
    await query(db, "DELETE FROM scene_drafts WHERE id=:id", id=identifier)


@router.get("/moderation/queue")
async def queue(db: Db, admin: Admin):
    return await many(
        db,
        """
        SELECT id,submitted,created_at,version FROM scene_drafts WHERE status='submitted' ORDER BY created_at LIMIT 50
    """,
    )


@router.post("/moderation/{identifier}")
async def review(identifier: UUID, body: SceneReview, db: Db, admin: Admin):
    entry = await one(
        db,
        "SELECT status,submitted,version FROM scene_drafts WHERE id=:id FOR UPDATE",
        id=identifier,
    )
    if not entry or entry.status != "submitted":
        raise reject("draft_not_found", 404)
    if entry.version != body.version:
        raise reject("scene_version_conflict")
    scene = Layout.model_validate(entry.submitted)
    status = "approved" if body.approve else "rejected"
    await query(
        db,
        """
        UPDATE scene_drafts SET status=:status,moderated=CAST(:scene AS jsonb),image=NULL,updated_at=now()
        WHERE id=:id
    """,
        status=status,
        scene=scene.model_dump_json() if body.approve else None,
        id=identifier,
    )
    await query(
        db,
        """
        INSERT INTO moderation_audit(admin_id,item_id,item_type,decision) VALUES (:admin,:id,'ai_scene',:status)
    """,
        admin=admin.id,
        id=identifier,
        status=status,
    )
    return {"status": status}


class ApplyLayout(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    property_id: str = Field(pattern=r"^[a-z0-9-]{1,64}$")
    version: int = Field(ge=0, le=2**31 - 2)


@router.post("/{identifier}/apply")
async def apply_layout(identifier: UUID, body: ApplyLayout, db: Db, player: Player):
    await lock_player(db, player.id)
    draft = await owned_draft(db, player.id, identifier)
    if draft.status != "approved":
        raise reject("draft_status")
    layout = SceneSave.model_validate({**draft.moderated, "version": body.version})
    return await persist_layout(db, player.id, body.property_id, layout)
