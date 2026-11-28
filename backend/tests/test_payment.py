from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.modules.payment.router import Event, signature, verify


def test_webhook_signature_freshness_and_currency():
    now = 1700000000
    secret = "local fixture webhook secret 2026"
    event = Event(
        id=uuid4(), order_id=uuid4(), status="confirmed", amount=10000, currency="VND"
    )
    body = event.model_dump_json().encode()
    signed = signature(body, now, secret)
    assert verify(body, now, signed, secret, now) == event
    with pytest.raises(HTTPException, match="403"):
        verify(body + b" ", now, signed, secret, now)
    with pytest.raises(HTTPException, match="403"):
        verify(body, now, signed, secret, now + 301)
    invalid = body.replace(b"VND", b"USD")
    with pytest.raises(HTTPException, match="422"):
        verify(invalid, now, signature(invalid, now, secret), secret, now)
