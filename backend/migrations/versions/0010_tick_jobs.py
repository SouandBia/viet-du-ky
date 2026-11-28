from alembic import op

revision = "0010_tick_jobs"
down_revision = "0009_upload_quota"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE tick_jobs (
            id uuid PRIMARY KEY,
            slot bigint NOT NULL REFERENCES ticks(slot) DEFERRABLE INITIALLY DEFERRED,
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)


def downgrade():
    op.execute("DROP TABLE tick_jobs")
