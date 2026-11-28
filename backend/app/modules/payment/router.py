import hmac
import time
from hashlib import sha256
from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Header, Request
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from app.core.config import settings
from app.core.dependencies import Admin, Db, Key, Player
from app.core.errors import reject
from app.database.session import many, one, query
from app.modules.player.commands import command, lock_player
from app.modules.wallet.service import post

router = APIRouter(prefix="/payments", tags=["Thanh toán demo"])
SKU = "demo-pack"
VND, XU = 10000, 30


class Order(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    sku: Literal["demo-pack"]
    demo_consent: Literal[True]


class Event(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    id: UUID
    order_id: UUID
    status: Literal["confirmed"]
    currency: Literal["VND"]
    amount: int = Field(gt=0, le=100000)


def enabled():
    if not settings().payment_enabled:
        raise reject("feature_disabled", 404)


def signature(raw: bytes, timestamp: int, secret: str):
    return hmac.new(
        secret.encode(), str(timestamp).encode() + b"." + raw, sha256
    ).hexdigest()


def verify(raw: bytes, timestamp: int, submitted: str, secret: str, now: int):
    expected = signature(raw, timestamp, secret)
    if abs(now - timestamp) > 300 or not hmac.compare_digest(
        expected.encode(), submitted.encode()
    ):
        raise reject("invalid_webhook_signature", 403)
    try:
        return Event.model_validate_json(raw)
    except ValidationError:
        raise reject("invalid_payment_event", 422) from None


@router.get("")
async def orders(db: Db, player: Player):
    enabled()
    return {
        "catalog": {"sku": SKU, "amount_vnd": VND, "credit_xu": XU},
        "orders": await many(
            db,
            """
        SELECT id,sku,amount_vnd,credit_xu,state FROM payment_orders
        WHERE player_id=:player ORDER BY created_at DESC LIMIT 50
    """,
            player=player.id,
        ),
    }


@router.post("/orders", status_code=201)
async def create(body: Order, db: Db, player: Player, key: Key):
    enabled()

    async def create_order():
        recent = await one(
            db,
            """
            SELECT count(*) AS total FROM payment_orders WHERE player_id=:player AND created_at>now()-interval '1 day'
        """,
            player=player.id,
        )
        if recent.total >= 3:
            raise reject("payment_daily_limit", 429)
        identifier = uuid4()
        await query(
            db,
            """
            INSERT INTO payment_orders(id,player_id,sku,amount_vnd,credit_xu,state)
            VALUES (:id,:player,:sku,:vnd,:xu,'pending')
        """,
            id=identifier,
            player=player.id,
            sku=SKU,
            vnd=VND,
            xu=XU,
        )
        return {"id": str(identifier), "state": "pending"}

    return await command(
        db, player.id, "mock_payment", key, body.model_dump(), create_order
    )


async def settle(db, event: Event, digest: str):
    order = await one(
        db, "SELECT player_id FROM payment_orders WHERE id=:id", id=event.order_id
    )
    if not order:
        raise reject("payment_not_found", 404)
    await lock_player(db, order.player_id)
    order = await one(
        db, "SELECT * FROM payment_orders WHERE id=:id FOR UPDATE", id=event.order_id
    )
    if order.amount_vnd != event.amount:
        raise reject("payment_mismatch", 422)
    previous = await one(
        db,
        "SELECT id,payload_hash FROM payment_events WHERE order_id=:id",
        id=event.order_id,
    )
    if previous:
        if previous.id != event.id or previous.payload_hash != digest:
            raise reject("payment_event_conflict")
        return {"state": "credited", "replayed": True}
    if order.state != "pending":
        raise reject("payment_status")
    recorded = await one(
        db,
        """
        INSERT INTO payment_events(id,order_id,payload_hash) VALUES (:event,:order,:hash)
        ON CONFLICT DO NOTHING RETURNING id
    """,
        event=event.id,
        order=event.order_id,
        hash=digest,
    )
    if not recorded:
        raise reject("payment_event_conflict")
    await post(
        db, order.player_id, order.credit_xu, "mock_payment", str(event.order_id)
    )
    await query(
        db, "UPDATE payment_orders SET state='credited' WHERE id=:id", id=event.order_id
    )
    return {"state": "credited", "replayed": False}


@router.post("/mock-webhook")
async def webhook(
    request: Request,
    db: Db,
    x_mock_timestamp: int = Header(),
    x_mock_signature: str = Header(),
):
    enabled()
    data = bytearray()
    async for chunk in request.stream():
        data.extend(chunk)
        if len(data) > 4096:
            raise reject("upload_too_large", 413)
    raw = bytes(data)
    event = verify(
        raw,
        x_mock_timestamp,
        x_mock_signature,
        settings().payment_webhook_secret.get_secret_value(),
        int(time.time()),
    )
    return await settle(db, event, sha256(raw).hexdigest())


@router.get("/reconciliation")
async def reconcile(db: Db, admin: Admin):
    enabled()
    return await many(
        db,
        """
        SELECT p.id,p.state,p.amount_vnd,p.credit_xu,l.amount AS posted_xu,e.id IS NOT NULL AS confirmed
        FROM payment_orders p LEFT JOIN payment_events e ON e.order_id=p.id
        LEFT JOIN ledger l ON l.player_id=p.player_id AND l.source='mock_payment' AND l.reference=p.id::text
        ORDER BY p.created_at DESC LIMIT 100
    """,
    )


@router.post("/reconciliation/{order_id}/simulate")
async def simulate(order_id: UUID, db: Db, admin: Admin):
    enabled()
    order = await one(
        db, "SELECT amount_vnd FROM payment_orders WHERE id=:id", id=order_id
    )
    if not order:
        raise reject("payment_not_found", 404)
    event = Event(
        id=order_id,
        order_id=order_id,
        amount=order.amount_vnd,
        currency="VND",
        status="confirmed",
    )
    raw = event.model_dump_json().encode()
    timestamp = int(time.time())
    secret = settings().payment_webhook_secret.get_secret_value()
    verified = verify(
        raw, timestamp, signature(raw, timestamp, secret), secret, timestamp
    )
    return await settle(db, verified, sha256(raw).hexdigest())


@router.post("/orders/{order_id}/cancel")
async def cancel(order_id: UUID, db: Db, player: Player):
    enabled()
    await lock_player(db, player.id)
    result = await one(
        db,
        """
        UPDATE payment_orders SET state='cancelled' WHERE id=:id AND player_id=:player AND state='pending' RETURNING id
    """,
        id=order_id,
        player=player.id,
    )
    if not result:
        raise reject("payment_not_found", 404)
    return {"state": "cancelled"}
