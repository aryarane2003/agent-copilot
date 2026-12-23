from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://copilot:copilot@localhost:5432/copilot"
    redis_url: str = "redis://localhost:6379/0"

    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-5-5"

    jwt_secret: str = "dev-secret-change-me"
    jwt_expire_minutes: int = 60

    rate_limit_per_minute: int = 20
    agent_max_steps: int = 6

    embedding_dim: int = 384


settings = Settings()
