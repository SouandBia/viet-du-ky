from alembic import op

revision = "0006_ai_scene"
down_revision = "0005_market"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE scene_drafts (
            id uuid PRIMARY KEY, player_id uuid NOT NULL REFERENCES players,
            provider text NOT NULL, version integer NOT NULL CHECK (version>0),
            status text NOT NULL CHECK (status IN ('draft','submitted','approved','rejected')),
            draft jsonb NOT NULL, submitted jsonb, moderated jsonb,
            image bytea CHECK (octet_length(image)<=2097152), image_expires_at timestamptz NOT NULL,
            created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("CREATE INDEX draft_owner ON scene_drafts(player_id,created_at DESC)")
    op.execute("""
        CREATE TABLE moderation_audit (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            admin_id uuid NOT NULL REFERENCES players, item_id uuid NOT NULL,
            item_type text NOT NULL, decision text NOT NULL, recorded_at timestamptz NOT NULL DEFAULT now()
        )
    """)


def downgrade():
    op.execute("DROP TABLE moderation_audit, scene_drafts")
