import pytest
from pydantic import ValidationError

from app.config import INSECURE_JWT_SECRETS, Settings

STRONG_SECRET = "x" * 48


def make(**overrides) -> Settings:
    # _env_file=None so a developer's local .env can't change test results.
    return Settings(_env_file=None, **overrides)


def test_development_allows_default_secret():
    assert make(environment="development").jwt_secret == "dev-secret-change-me"


def test_production_accepts_strong_secret():
    assert make(environment="production", jwt_secret=STRONG_SECRET).jwt_secret == STRONG_SECRET


def test_production_rejects_default_secret():
    with pytest.raises(ValidationError, match="JWT_SECRET"):
        make(environment="production")


@pytest.mark.parametrize("secret", sorted(INSECURE_JWT_SECRETS))
def test_production_rejects_known_placeholders(secret):
    with pytest.raises(ValidationError, match="JWT_SECRET"):
        make(environment="production", jwt_secret=secret)


def test_production_rejects_short_secret():
    with pytest.raises(ValidationError, match="at least 32"):
        make(environment="production", jwt_secret="short-but-unique")
