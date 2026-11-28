from alembic import op

revision = "0005_market"
down_revision = "0004_economy"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("ALTER TABLE npc_visits ADD COLUMN reallocated_from text")
    op.execute("""
        CREATE TABLE market_snapshots (
            slot bigint NOT NULL REFERENCES ticks, location_id text NOT NULL REFERENCES locations,
            raw_price integer NOT NULL CHECK (raw_price BETWEEN 2 AND 5),
            reference_price integer NOT NULL CHECK (reference_price BETWEEN 14 AND 24),
            demand double precision NOT NULL CHECK (demand BETWEEN 0.75 AND 1.25),
            signal jsonb NOT NULL,
            PRIMARY KEY(slot,location_id)
        )
    """)
    op.execute("CREATE INDEX market_region ON market_snapshots(location_id,slot DESC)")
    op.execute("""
        CREATE TABLE campaigns (
            id uuid PRIMARY KEY, player_id uuid NOT NULL REFERENCES shops, game_day date NOT NULL,
            amount integer NOT NULL CHECK (amount BETWEEN 1 AND 30)
        )
    """)
    op.execute("CREATE INDEX campaign_player_day ON campaigns(player_id,game_day)")


def downgrade():
    op.execute("DROP TABLE campaigns, market_snapshots")
    op.execute("ALTER TABLE npc_visits DROP COLUMN reallocated_from")
