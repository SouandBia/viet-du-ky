from app.core.errors import reject
from app.database.session import many, one, query


async def add(
    db, player, kind: str, quantity: int, cost: int, quality: int, reference: str
):
    lot = await one(
        db,
        """
        INSERT INTO inventory_lots(player_id,kind,quantity,unit_cost,quality,reference)
        VALUES (:player,:kind,:qty,:cost,:quality,:ref) RETURNING id
    """,
        player=player,
        kind=kind,
        qty=quantity,
        cost=cost,
        quality=quality,
        ref=reference,
    )
    await move(db, lot.id, quantity, reference)


async def move(db, lot: int, quantity: int, reference: str):
    await query(
        db,
        "INSERT INTO inventory_movements(lot_id,quantity,reference) VALUES (:lot,:qty,:ref)",
        lot=lot,
        qty=quantity,
        ref=reference,
    )


async def consume(
    db, player, kind: str, quantity: int, reference: str
) -> tuple[int, int]:
    # All consumers acquire the player lock before altering lots.
    lots = await many(
        db,
        """
        SELECT id,quantity,unit_cost,quality FROM inventory_lots
        WHERE player_id=:player AND kind=:kind AND quantity>0 ORDER BY id LIMIT :qty FOR UPDATE
    """,
        player=player,
        kind=kind,
        qty=quantity,
    )
    if sum(lot["quantity"] for lot in lots) < quantity:
        raise reject("insufficient_stock")
    remaining, cost, quality = quantity, 0, 0
    for lot in lots:
        taken = min(remaining, lot["quantity"])
        await query(
            db,
            "UPDATE inventory_lots SET quantity=quantity-:qty WHERE id=:id",
            qty=taken,
            id=lot["id"],
        )
        await move(db, lot["id"], -taken, reference)
        cost += taken * lot["unit_cost"]
        quality += taken * lot["quality"]
        remaining -= taken
        if not remaining:
            break
    return cost, quality // quantity


async def snapshot(db, player):
    return await many(
        db,
        """
        SELECT kind,sum(quantity) AS quantity,sum(quantity*unit_cost) AS value_xu
        FROM inventory_lots WHERE player_id=:player AND quantity>0 GROUP BY kind ORDER BY kind
    """,
        player=player,
    )
