from alembic import op

revision = "0007_community"
down_revision = "0006_ai_scene"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE TABLE storefronts (
            player_id uuid PRIMARY KEY REFERENCES shops,
            state text NOT NULL CHECK (state IN ('pending','approved','hidden')),
            listing jsonb NOT NULL, updated_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE TABLE human_visits (
            host uuid NOT NULL REFERENCES storefronts, visitor uuid NOT NULL REFERENCES players, game_day date NOT NULL,
            PRIMARY KEY(host,visitor,game_day), CHECK(host<>visitor)
        )
    """)
    op.execute("""
        CREATE TABLE brand_claims (
            id uuid PRIMARY KEY, player_id uuid NOT NULL REFERENCES shops,
            brand text NOT NULL, address text NOT NULL, proof text NOT NULL,
            state text NOT NULL CHECK (state IN ('pending','approved','rejected','withdrawn')),
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute(
        "CREATE UNIQUE INDEX active_claim ON brand_claims(player_id) WHERE state IN ('pending','approved')"
    )
    op.execute("""
        CREATE TABLE community_reports (
            id uuid PRIMARY KEY, reporter uuid NOT NULL REFERENCES players,
            host uuid NOT NULL REFERENCES storefronts, reason text NOT NULL,
            state text NOT NULL DEFAULT 'open' CHECK (state IN ('open','resolved')),
            created_at timestamptz NOT NULL DEFAULT now(), CHECK(host<>reporter)
        )
    """)
    op.execute(
        "CREATE UNIQUE INDEX one_open_report ON community_reports(reporter,host) WHERE state='open'"
    )
    op.execute("""
        CREATE TABLE friendships (
            lower_id uuid NOT NULL REFERENCES players, upper_id uuid NOT NULL REFERENCES players,
            from_id uuid NOT NULL REFERENCES players, accepted boolean NOT NULL DEFAULT false,
            PRIMARY KEY(lower_id,upper_id), CHECK(lower_id<upper_id AND from_id IN(lower_id,upper_id))
        )
    """)


def downgrade():
    op.execute(
        "DROP TABLE friendships, community_reports, brand_claims, human_visits, storefronts"
    )
