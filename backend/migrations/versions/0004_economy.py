from alembic import op

revision = "0004_economy"
down_revision = "0003_career"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE shops (
            player_id uuid PRIMARY KEY REFERENCES players, property_id text NOT NULL REFERENCES properties,
            name text NOT NULL, price integer NOT NULL CHECK (price BETWEEN 1 AND 300),
            is_open boolean NOT NULL, trained_staff boolean NOT NULL DEFAULT false,
            registered_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE TABLE ticks (
            slot bigint PRIMARY KEY, seed bigint NOT NULL, policy jsonb NOT NULL,
            potential integer NOT NULL CHECK (potential>=0), created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE TABLE npc_visits (
            slot bigint REFERENCES ticks, npc_id text NOT NULL, player_id uuid REFERENCES shops,
            strategy text NOT NULL, candidate_count integer NOT NULL CHECK (candidate_count>=0),
            arrived boolean NOT NULL, reason text NOT NULL, probability double precision NOT NULL
                CHECK (probability BETWEEN 0 AND 1),
            satisfaction integer CHECK (satisfaction BETWEEN 0 AND 100), is_returning boolean NOT NULL,
            PRIMARY KEY(slot,npc_id), CHECK (player_id IS NOT NULL OR NOT arrived)
        )
    """)
    op.execute("CREATE INDEX visits_by_shop ON npc_visits(player_id, slot DESC)")
    op.execute("""
        CREATE TABLE sales (
            slot bigint NOT NULL, npc_id text NOT NULL, player_id uuid NOT NULL REFERENCES shops,
            price integer NOT NULL CHECK (price>0), cogs integer NOT NULL CHECK (cogs>=0),
            PRIMARY KEY(slot,npc_id), FOREIGN KEY(slot,npc_id) REFERENCES npc_visits
        )
    """)
    op.execute("CREATE INDEX sales_by_shop ON sales(player_id, slot DESC)")


def downgrade():
    op.execute("DROP TABLE sales, npc_visits, ticks, shops")
