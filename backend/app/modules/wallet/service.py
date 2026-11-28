from uuid import UUID

from app.core.errors import reject
from app.database.session import one, query


async def post(db, player: UUID, amount: int, source: str, reference: str):
    if type(amount) is not int or not 0 < abs(amount) <= 10**12:
        raise ValueError("invalid xu amount")
    await query(
        db,
        "SELECT balance FROM wallet WHERE player_id=:player FOR UPDATE",
        player=player,
    )
    prior = await one(
        db,
        """
        SELECT amount FROM ledger WHERE player_id=:player AND source=:source AND reference=:reference
    """,
        player=player,
        source=source,
        reference=reference,
    )
    if prior is not None:
        if prior.amount != amount:
            raise reject("ledger_reference_conflict")
        return
    changed = await one(
        db,
        """
        UPDATE wallet SET balance=balance+:amount
        WHERE player_id=:player AND balance+:amount >= 0 RETURNING balance
    """,
        player=player,
        amount=amount,
    )
    if changed is None:
        raise reject("insufficient_xu")
    await query(
        db,
        """
        INSERT INTO ledger(player_id,amount,source,reference) VALUES (:player,:amount,:source,:reference)
    """,
        player=player,
        amount=amount,
        source=source,
        reference=reference,
    )
