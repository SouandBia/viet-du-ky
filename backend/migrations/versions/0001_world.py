from alembic import op

revision = "0001_world"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.execute("""
        CREATE TABLE players (
            id uuid PRIMARY KEY, username text NOT NULL UNIQUE,
            password_hash text NOT NULL, display_name text NOT NULL,
            role text NOT NULL DEFAULT 'player' CHECK (role IN ('player','admin')),
            avatar text NOT NULL DEFAULT 'jade' CHECK (avatar IN ('jade','clay','indigo')),
            created_at timestamptz NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE TABLE sessions (
            id uuid PRIMARY KEY, player_id uuid NOT NULL REFERENCES players,
            token_hash text UNIQUE NOT NULL, expires_at timestamptz NOT NULL,
            revoked_at timestamptz
        )
    """)
    op.execute("CREATE INDEX sessions_player ON sessions(player_id)")
    op.execute("""
        CREATE TABLE wallet (
            player_id uuid PRIMARY KEY REFERENCES players,
            balance bigint NOT NULL DEFAULT 0 CHECK (balance >= 0)
        )
    """)
    op.execute("""
        CREATE TABLE ledger (
            id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            player_id uuid NOT NULL REFERENCES wallet, amount bigint NOT NULL CHECK (amount <> 0),
            source text NOT NULL, reference text NOT NULL,
            recorded_at timestamptz NOT NULL DEFAULT now(),
            UNIQUE(player_id, source, reference)
        )
    """)
    op.execute("""
        CREATE FUNCTION ledger_immutable() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN RAISE EXCEPTION 'ledger is append-only'; END;
        $$
    """)
    op.execute("""CREATE TRIGGER ledger_immutable BEFORE UPDATE OR DELETE OR TRUNCATE ON ledger
                  FOR EACH STATEMENT EXECUTE FUNCTION ledger_immutable()""")
    op.execute("""
        CREATE TABLE locations (
            id text PRIMARY KEY, name text NOT NULL, scene_id text NOT NULL UNIQUE,
            position geometry(Point,4326) NOT NULL, source text NOT NULL
        )
    """)
    op.execute("""
        CREATE TABLE protected_areas (
            id text PRIMARY KEY, location_id text NOT NULL REFERENCES locations,
            label text NOT NULL, source text NOT NULL,
            shape geometry(Polygon,4326) NOT NULL CHECK (ST_IsValid(shape) AND NOT ST_IsEmpty(shape))
        )
    """)
    op.execute("CREATE INDEX protected_spatial ON protected_areas USING GIST(shape)")
    op.execute("""
        CREATE TABLE properties (
            id text PRIMARY KEY, location_id text NOT NULL REFERENCES locations,
            kind text NOT NULL CHECK (kind IN ('starter','commercial','production','agriculture','residential','pending')),
            label text NOT NULL, rent integer NOT NULL CHECK (rent >= 0),
            approved boolean NOT NULL DEFAULT false, source text NOT NULL,
            shape geometry(Polygon,4326) NOT NULL CHECK (ST_IsValid(shape) AND NOT ST_IsEmpty(shape))
        )
    """)
    op.execute("CREATE INDEX property_spatial ON properties USING GIST(shape)")
    op.execute("CREATE SEQUENCE starter_plot_number START 0 MINVALUE 0 MAXVALUE 999999")
    op.execute("""
        CREATE TABLE leases (
            id uuid PRIMARY KEY, player_id uuid NOT NULL REFERENCES players,
            property_id text NOT NULL REFERENCES properties, is_starter boolean NOT NULL DEFAULT false,
            expires_at timestamptz, ended_at timestamptz,
            CHECK ((is_starter AND expires_at IS NULL AND ended_at IS NULL)
                OR (NOT is_starter AND expires_at IS NOT NULL))
        )
    """)
    op.execute("CREATE UNIQUE INDEX one_starter ON leases(player_id) WHERE is_starter")
    op.execute(
        "CREATE UNIQUE INDEX one_active_lease ON leases(property_id) WHERE ended_at IS NULL"
    )
    op.execute("CREATE INDEX leases_player ON leases(player_id)")
    op.execute("""
        CREATE TABLE player_commands (
            player_id uuid NOT NULL REFERENCES players, operation text NOT NULL, key uuid NOT NULL,
            input jsonb NOT NULL, result jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT now(),
            PRIMARY KEY(player_id, operation, key)
        )
    """)


def downgrade():
    op.execute(
        "DROP TABLE player_commands, leases, properties, protected_areas, locations, ledger, wallet, sessions, players"
    )
    op.execute("DROP FUNCTION ledger_immutable()")
    op.execute("DROP SEQUENCE starter_plot_number")
