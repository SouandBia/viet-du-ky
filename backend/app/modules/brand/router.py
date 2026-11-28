import re
from uuid import UUID, uuid4

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import IntegrityError

from app.core.dependencies import Admin, Db, Player
from app.core.errors import reject
from app.database.session import many, one, query
from app.modules.ai_scene.router import Review
from app.modules.community.router import enabled
from app.modules.player.commands import lock_player

router = APIRouter(prefix="/brands", tags=["Quyền thương hiệu"])


class Venue(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    lng: float = Field(ge=102, le=118)
    lat: float = Field(ge=8, le=24)
    publish_address: bool = False


class Claim(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)
    brand: str = Field(min_length=2, max_length=80)
    address: str = Field(min_length=6, max_length=160)
    proof: str = Field(min_length=12, max_length=1000)
    consent: bool
    venue: Venue | None = None


class BrandReview(Review):
    registry_key: str | None = Field(default=None, max_length=100)


@router.get("")
async def claims(db: Db, player: Player):
    enabled()
    return await many(
        db,
        """
        SELECT id,brand,state,created_at,venue IS NOT NULL AS real_request,
            registry_key IS NOT NULL AS verified FROM brand_claims
        WHERE player_id=:player ORDER BY created_at DESC LIMIT 30
    """,
        player=player.id,
    )


@router.post("", status_code=201)
async def claim(body: Claim, db: Db, player: Player):
    enabled()
    if not body.consent:
        raise reject("consent_required", 422)
    await lock_player(db, player.id)
    shop = await one(
        db, "SELECT property_id FROM shops WHERE player_id=:id", id=player.id
    )
    if not shop:
        raise reject("shop_closed")
    venue = body.venue
    row = await one(
        db,
        """
        INSERT INTO brand_claims(id,player_id,brand,address,proof,state,venue,venue_property_id,publish_address)
        VALUES (:id,:player,:brand,:address,:proof,'pending',
            ST_SetSRID(ST_MakePoint(:lng,:lat),4326),:property,:publish)
        ON CONFLICT DO NOTHING RETURNING id
    """,
        id=uuid4(),
        player=player.id,
        brand=body.brand,
        address=body.address,
        proof=body.proof,
        lng=venue.lng if venue else None,
        lat=venue.lat if venue else None,
        property=shop.property_id if venue else None,
        publish=venue.publish_address if venue else False,
    )
    if not row:
        raise reject("brand_claim_exists")
    return {"id": row.id, "state": "pending"}


async def clear_claim(db, identifier, owner):
    return await one(
        db,
        """
        UPDATE brand_claims SET state='withdrawn',proof='',address='',registry_key=NULL,
            venue=NULL,venue_property_id=NULL,publish_address=false
        WHERE id=:id AND (CAST(:owner AS uuid) IS NULL OR player_id=:owner) AND state IN ('pending','approved')
        RETURNING id
    """,
        id=identifier,
        owner=owner,
    )


@router.delete("/{identifier}", status_code=204)
async def withdraw(identifier: UUID, db: Db, player: Player):
    enabled()
    await clear_claim(db, identifier, player.id)


@router.get("/moderation")
async def review_queue(db: Db, admin: Admin):
    enabled()
    return await many(
        db,
        """
        SELECT id,brand,address,proof,created_at,ST_X(venue) AS lng,ST_Y(venue) AS lat,publish_address
        FROM brand_claims WHERE state='pending' ORDER BY created_at LIMIT 30
    """,
    )


async def audit(db, administrator, identifier, state):
    await query(
        db,
        """
        INSERT INTO moderation_audit(admin_id,item_id,item_type,decision)
        VALUES (:admin,:id,'brand',:state)
    """,
        admin=administrator,
        id=identifier,
        state=state,
    )


@router.get("/moderation/verified")
async def verified_venues(db: Db, admin: Admin):
    enabled()
    return await many(
        db,
        """
        SELECT id,brand,venue_property_id FROM brand_claims
        WHERE state='approved' AND registry_key IS NOT NULL ORDER BY created_at DESC LIMIT 100
    """,
    )


@router.post("/moderation/{identifier}")
async def review(identifier: UUID, body: BrandReview, db: Db, admin: Admin):
    enabled()
    incoming = await one(
        db,
        """
        SELECT b.venue_property_id,s.property_id
        FROM brand_claims b JOIN shops s ON s.player_id=b.player_id
        WHERE b.id=:id AND b.state='pending' FOR UPDATE OF b
    """,
        id=identifier,
    )
    if not incoming:
        raise reject("claim_not_found", 404)
    key = None
    if body.approve and incoming.venue_property_id:
        if incoming.venue_property_id != incoming.property_id:
            raise reject("verification_property_changed")
        raw = (body.registry_key or "").strip().upper()
        if not re.fullmatch(r"[A-Z0-9 .:/_-]+", raw):
            raise reject("registry_key_required", 422)
        key = re.sub(r"[^A-Z0-9]", "", raw)
        if not 6 <= len(key) <= 64:
            raise reject("registry_key_required", 422)
    elif body.registry_key is not None:
        raise reject("registry_key_not_allowed", 422)
    state = "approved" if body.approve else "rejected"
    try:
        await query(
            db,
            """
            UPDATE brand_claims SET state=:state,proof='',registry_key=:key,
            address=CASE WHEN CAST(:key AS text) IS NULL OR NOT publish_address THEN '' ELSE address END,
            venue=CASE WHEN CAST(:key AS text) IS NULL THEN NULL ELSE venue END,
            venue_property_id=CASE WHEN CAST(:key AS text) IS NULL THEN NULL ELSE venue_property_id END,
            publish_address=publish_address AND :key IS NOT NULL
            WHERE id=:id
        """,
            state=state,
            key=key,
            id=identifier,
        )
    except IntegrityError:
        raise reject("verified_venue_exists") from None
    await audit(db, admin.id, identifier, "verified_real" if key else state)
    return {"state": state}


@router.delete("/moderation/{identifier}", status_code=204)
async def revoke(identifier: UUID, db: Db, admin: Admin):
    enabled()
    if not await clear_claim(db, identifier, None):
        raise reject("claim_not_found", 404)
    await audit(db, admin.id, identifier, "revoked")
