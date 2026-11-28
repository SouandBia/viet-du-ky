from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL, make_url

from app.core.treasure_policy import TreasurePolicy

ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(ROOT / ".env", ".env"), extra="ignore", hide_input_in_errors=True
    )
    app_env: Literal["development", "test"] = "development"
    cors_origins: str = "http://localhost:5173"
    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_db: str = "vietduky"
    postgres_user: str = "vietduky"
    postgres_password: SecretStr = SecretStr("")
    database_url: SecretStr = SecretStr("")
    jwt_secret_key: SecretStr
    jwt_access_token_minutes: int = Field(15, ge=1, le=60)
    jwt_refresh_token_days: int = Field(7, ge=1, le=30)
    cookie_secure: bool = False
    redis_url: SecretStr = SecretStr("redis://redis:6379/0")
    celery_broker_url: SecretStr = SecretStr("redis://redis:6379/1")
    celery_result_backend: SecretStr = SecretStr("redis://redis:6379/2")
    simulation_seed: int = 42
    simulation_tick_seconds: int = Field(60, ge=10, le=3600)
    npc_uniform_weight: int = Field(40, gt=0)
    npc_revenue_weight: int = Field(30, gt=0)
    npc_trend_weight: int = Field(20, gt=0)
    npc_marketing_weight: int = Field(10, gt=0)
    market_enabled: bool = False
    ai_scene_enabled: bool = False
    ai_provider: Literal["mock"] = "mock"
    weather_provider: Literal["mock"] = "mock"
    trend_provider: Literal["mock"] = "mock"
    payment_provider: Literal["mock"] = "mock"
    osm_data_mode: Literal["fixture", "reviewed"] = "fixture"
    ai_real_provider_enabled: bool = False
    payment_real_enabled: bool = False
    brand_publication_enabled: bool = False
    payment_enabled: bool = False
    community_enabled: bool = False
    payment_webhook_secret: SecretStr = SecretStr("")
    langfuse_enabled: bool = False
    treasure_chest_enabled: bool = True
    treasure_chest_total_coins: int = TreasurePolicy.model_fields["total_coins"].default
    treasure_chest_max_claims: int = TreasurePolicy.model_fields["max_claims"].default
    treasure_chest_reset_hours: int = TreasurePolicy.model_fields["reset_hours"].default
    treasure_chest_max_daily_claims_per_user: int = TreasurePolicy.model_fields[
        "max_daily_claims_per_user"
    ].default
    treasure_chest_random_min_reward: int = TreasurePolicy.model_fields[
        "random_min_reward"
    ].default
    treasure_chest_random_max_reward: int = TreasurePolicy.model_fields[
        "random_max_reward"
    ].default
    treasure_chest_global_daily_coins: int = TreasurePolicy.model_fields[
        "global_daily_coins"
    ].default
    treasure_chest_requests_per_minute: int = TreasurePolicy.model_fields[
        "requests_per_minute"
    ].default

    @model_validator(mode="after")
    def validate_configuration(self):
        if len(self.jwt_secret_key.get_secret_value()) < 32:
            raise ValueError("JWT_SECRET_KEY requires at least 32 characters")
        if not (
            self.database_url.get_secret_value()
            or self.postgres_password.get_secret_value()
        ):
            raise ValueError("DATABASE_URL or POSTGRES_PASSWORD is required")
        if any(
            (
                self.ai_real_provider_enabled,
                self.payment_real_enabled,
                self.langfuse_enabled,
            )
        ):
            raise ValueError(
                "Real payment, AI and telemetry integrations are disabled in this build"
            )
        if (
            self.payment_enabled
            and len(self.payment_webhook_secret.get_secret_value()) < 32
        ):
            raise ValueError(
                "PAYMENT_WEBHOOK_SECRET requires at least 32 characters in mock mode"
            )
        if sum(self.allocation_weights.values()) != 100:
            raise ValueError("NPC allocation weights must add up to 100")
        if any("*" in origin for origin in self.origins):
            raise ValueError("CORS_ORIGINS must use exact origins")
        self.treasure_policy()
        return self

    def treasure_policy(self) -> TreasurePolicy:
        return TreasurePolicy.model_validate(
            {
                name: getattr(self, "treasure_chest_" + name)
                for name in TreasurePolicy.model_fields
            }
        )

    @property
    def origins(self) -> list[str]:
        return [
            origin.strip() for origin in self.cors_origins.split(",") if origin.strip()
        ]

    @property
    def allocation_weights(self) -> dict[str, int]:
        return {
            "uniform": self.npc_uniform_weight,
            "revenue": self.npc_revenue_weight,
            "trend": self.npc_trend_weight,
            "marketing": self.npc_marketing_weight,
        }

    @property
    def db_url(self) -> URL:
        if self.database_url.get_secret_value():
            return make_url(self.database_url.get_secret_value()).set(
                drivername="postgresql+asyncpg"
            )
        return URL.create(
            "postgresql+asyncpg",
            self.postgres_user,
            self.postgres_password.get_secret_value(),
            self.postgres_host,
            self.postgres_port,
            self.postgres_db,
        )


@lru_cache
def settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
