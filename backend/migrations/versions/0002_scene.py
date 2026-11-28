from alembic import op

revision = "0002_scene"
down_revision = "0001_world"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE layouts (
            property_id text NOT NULL REFERENCES properties,
            player_id uuid NOT NULL REFERENCES players,
            version integer NOT NULL CHECK (version>=1),
            scene jsonb NOT NULL,
            updated_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY(property_id,player_id)
        )
    """)


def downgrade():
    op.execute("DROP TABLE layouts")
