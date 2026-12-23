from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Values that ship in the repo (code defaults, .env.example) and so must never sign real tokens.
INSECURE_JWT_SECRETS = {
    "",
    "dev-secret-change-me",
    "change-me-to-a-long-string",
    "change-me-to-a-long-random-string",
}
MIN_JWT_SECRET_LENGTH = 32


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: Literal["development", "production"] = "development"

    database_url: str = "postgresql+asyncpg://copilot:copilot@localhost:5432/copilot"
    redis_url: str = "redis://localhost:6379/0"

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-5-5"

    jwt_secret: str = "dev-secret-change-me"
    jwt_expire_minutes: int = 60

    rate_limit_per_minute: int = 20
    agent_max_steps: int = 6

    embedding_dim: int = 384

    @model_validator(mode="after")
    def require_strong_jwt_secret_in_production(self) -> "Settings":
        """Fail fast at startup instead of silently signing tokens with a public secret."""
        if self.environment != "production":
            return self
        if self.jwt_secret in INSECURE_JWT_SECRETS or len(self.jwt_secret) < MIN_JWT_SECRET_LENGTH:
            raise ValueError(
                "JWT_SECRET must be set to a random value of at least "
                f"{MIN_JWT_SECRET_LENGTH} characters when ENVIRONMENT=production. "
                'Generate one with: python3 -c "import secrets; print(secrets.token_urlsafe(48))"'
            )
        return self


settings = Settings()
