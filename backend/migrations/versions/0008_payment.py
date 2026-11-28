from alembic import op

revision = "0008_payment"
down_revision = "0007_community"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE payment_orders (
            id uuid PRIMARY KEY, player_id uuid NOT NULL REFERENCES players,
            sku text NOT NULL, amount_vnd integer NOT NULL CHECK(amount_vnd>0),
            credit_xu integer NOT NULL CHECK(credit_xu>0),
            state text NOT NULL CHECK(state IN ('pending','credited','cancelled')),
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute(
        "CREATE INDEX payment_player ON payment_orders(player_id,created_at DESC)"
    )
    op.execute("""
        CREATE TABLE payment_events (
            id uuid PRIMARY KEY, order_id uuid NOT NULL UNIQUE REFERENCES payment_orders,
            payload_hash text NOT NULL, received_at timestamptz NOT NULL DEFAULT now()
        )
    """)


def downgrade():
    op.execute("DROP TABLE payment_events, payment_orders")
