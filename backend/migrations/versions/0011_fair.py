from alembic import op

revision = "0011_fair"
down_revision = "0010_tick_jobs"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE fair_entries (
            week_start date NOT NULL,
            player_id uuid NOT NULL REFERENCES storefronts,
            entered_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY(week_start,player_id)
        )
    """)


def downgrade():
    op.execute("DROP TABLE fair_entries")
