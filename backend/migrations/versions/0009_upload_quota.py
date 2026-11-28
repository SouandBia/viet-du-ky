from alembic import op

revision = "0009_upload_quota"
down_revision = "0008_payment"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE scene_upload_usage (
            player_id uuid NOT NULL REFERENCES players, game_day date NOT NULL,
            uses integer NOT NULL CHECK(uses BETWEEN 1 AND 5), PRIMARY KEY(player_id, game_day)
        )
    """)
    op.execute("""
        INSERT INTO scene_upload_usage
        SELECT player_id,(created_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::date,LEAST(5,count(*))
        FROM scene_drafts GROUP BY 1,2
    """)


def downgrade():
    op.execute("DROP TABLE scene_upload_usage")
