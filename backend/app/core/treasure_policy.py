from pydantic import BaseModel, ConfigDict, Field, model_validator


class TreasurePolicy(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    total_coins: int = Field(1000, ge=1, le=1_000_000)
    max_claims: int = Field(20, ge=1, le=500)
    reset_hours: int = Field(24, ge=1, le=720)
    max_daily_claims_per_user: int = Field(50, ge=1, le=500)
    random_min_reward: int = Field(0, ge=0, le=1_000_000)
    random_max_reward: int = Field(200, ge=1, le=1_000_000)
    global_daily_coins: int = Field(100_000, ge=1, le=100_000_000)
    requests_per_minute: int = Field(12, ge=1, le=100)

    @model_validator(mode="after")
    def validate_budget(self):
        if self.total_coins < self.max_claims:
            raise ValueError("total_coins must cover at least one xu per equal reward")
        if (
            not self.random_min_reward * self.max_claims
            <= self.total_coins
            <= self.random_max_reward * self.max_claims
        ):
            raise ValueError("random reward bounds cannot fill this budget")
        if self.global_daily_coins < max(
            self.random_max_reward,
            (self.total_coins + self.max_claims - 1) // self.max_claims,
        ):
            raise ValueError("daily cap must cover the largest possible reward")
        return self
