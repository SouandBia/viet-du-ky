from alembic import op

revision = "0003_career"
down_revision = "0002_scene"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE careers (
            player_id uuid NOT NULL REFERENCES players,
            quest_version integer NOT NULL,
            step integer NOT NULL CHECK (step BETWEEN 1 AND 8),
            PRIMARY KEY(player_id,quest_version)
        )
    """)
    op.execute("""
        CREATE TABLE inventory_lots (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            player_id uuid NOT NULL REFERENCES players,
            kind text NOT NULL CHECK (kind IN ('sweet_potato','khoai_gieo')),
            quantity integer NOT NULL CHECK (quantity>=0),
            unit_cost integer NOT NULL CHECK (unit_cost>=0),
            quality integer NOT NULL CHECK (quality BETWEEN 0 AND 100),
            reference text NOT NULL,
            UNIQUE(player_id,kind,reference)
        )
    """)
    op.execute(
        "CREATE INDEX inventory_fifo ON inventory_lots(player_id,kind,id) WHERE quantity>0"
    )
    op.execute("""
        CREATE TABLE inventory_movements (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            lot_id bigint NOT NULL REFERENCES inventory_lots,
            quantity integer NOT NULL CHECK (quantity<>0),
            reference text NOT NULL, recorded_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE(lot_id,reference)
        )
    """)
    op.execute("""
        CREATE TABLE batches (
            id uuid PRIMARY KEY, player_id uuid NOT NULL REFERENCES players,
            recipe_version integer NOT NULL, cost integer NOT NULL CHECK (cost>=0),
            heat integer NOT NULL CHECK (heat BETWEEN 25 AND 90),
            minutes integer NOT NULL CHECK (minutes BETWEEN 1 AND 20),
            material_quality integer NOT NULL CHECK (material_quality BETWEEN 0 AND 100),
            ready_at timestamptz NOT NULL,
            completed_at timestamptz,
            quality integer CHECK (quality BETWEEN 0 AND 100)
        )
    """)
    op.execute(
        "CREATE UNIQUE INDEX one_pending_batch ON batches(player_id) WHERE completed_at IS NULL"
    )


def downgrade():
    op.execute("DROP TABLE batches, inventory_movements, inventory_lots, careers")
