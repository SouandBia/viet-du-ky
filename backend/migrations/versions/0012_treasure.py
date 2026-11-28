from alembic import op

revision = "0012_treasure"
down_revision = "0011_fair"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE brand_claims
        ADD COLUMN venue geometry(Point,4326),
        ADD COLUMN venue_property_id text REFERENCES properties,
        ADD COLUMN registry_key text,
        ADD COLUMN publish_address boolean NOT NULL DEFAULT false,
        ADD CONSTRAINT verified_venue_fields CHECK (
            (venue IS NULL) = (venue_property_id IS NULL)
            AND (registry_key IS NULL OR (venue IS NOT NULL AND state = 'approved'))
            AND (NOT publish_address OR venue IS NOT NULL)
        )
    """)
    op.execute(
        "CREATE UNIQUE INDEX unique_verified_venue ON brand_claims(registry_key) WHERE registry_key IS NOT NULL"
    )
    op.execute("""
        CREATE TABLE treasure_policy (
            singleton boolean PRIMARY KEY DEFAULT true CHECK(singleton),
            version integer NOT NULL CHECK(version>0),
            policy jsonb NOT NULL
        )
    """)
    op.execute("""
        CREATE TABLE treasure_chests (
            id uuid PRIMARY KEY, shop_id uuid NOT NULL REFERENCES shops(player_id),
            starts_at timestamptz NOT NULL, resets_at timestamptz NOT NULL CHECK(resets_at>starts_at),
            strategy text NOT NULL CHECK(strategy IN ('RANDOM_DISTRIBUTION','EQUAL_DISTRIBUTION')),
            policy_version integer NOT NULL CHECK(policy_version>=0),
            total_coins integer NOT NULL CHECK(total_coins>=max_claims),
            max_claims integer NOT NULL CHECK(max_claims>0),
            coins_remaining integer NOT NULL CHECK(coins_remaining BETWEEN 0 AND total_coins),
            opened integer NOT NULL DEFAULT 0 CHECK(opened BETWEEN 0 AND max_claims),
            CHECK(opened<max_claims OR coins_remaining=0), UNIQUE(shop_id,starts_at)
        )
    """)
    op.execute("""
        CREATE TABLE treasure_chest_rewards (
            chest_id uuid NOT NULL REFERENCES treasure_chests,
            position integer NOT NULL CHECK(position>0), amount integer NOT NULL CHECK(amount>=0),
            PRIMARY KEY(chest_id,position)
        )
    """)
    op.execute("""
        CREATE TABLE treasure_visits (
            chest_id uuid NOT NULL REFERENCES treasure_chests,
            player_id uuid NOT NULL REFERENCES players, property_id text NOT NULL REFERENCES properties,
            PRIMARY KEY(chest_id,player_id)
        )
    """)
    op.execute("""
        CREATE TABLE treasure_chest_claims (
            chest_id uuid NOT NULL, player_id uuid NOT NULL, position integer NOT NULL,
            store_name text NOT NULL, game_day date NOT NULL, claimed_at timestamptz NOT NULL,
            PRIMARY KEY(chest_id,player_id), UNIQUE(chest_id,position),
            FOREIGN KEY(chest_id,position) REFERENCES treasure_chest_rewards,
            FOREIGN KEY(chest_id,player_id) REFERENCES treasure_visits
        )
    """)
    op.execute(
        "CREATE INDEX treasure_claims_player_day ON treasure_chest_claims(player_id,game_day,claimed_at DESC)"
    )
    op.execute(
        "CREATE INDEX treasure_claims_history ON treasure_chest_claims(player_id,claimed_at DESC)"
    )
    op.execute("""
        CREATE TABLE treasure_daily_mint (
            game_day date PRIMARY KEY, coins bigint NOT NULL CHECK(coins>=0)
        )
    """)


def downgrade():
    op.execute(
        "DROP TABLE treasure_daily_mint, treasure_chest_claims, treasure_visits, treasure_chest_rewards, treasure_chests, treasure_policy"
    )
    op.execute("DROP INDEX unique_verified_venue")
    op.execute("""
        ALTER TABLE brand_claims DROP CONSTRAINT verified_venue_fields,
        DROP COLUMN publish_address, DROP COLUMN registry_key, DROP COLUMN venue_property_id, DROP COLUMN venue
    """)
