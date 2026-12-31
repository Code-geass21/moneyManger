from functools import lru_cache
from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_version: str = Field(default="0.1.0", alias="APP_VERSION")
    testing: bool = Field(default=False, alias="TESTING")
    database_url: str = Field(default="", alias="DATABASE_URL")
    postgres_password: str = Field(default="", alias="POSTGRES_PASSWORD")
    jwt_secret: str = Field(default="", alias="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=10080, alias="JWT_EXPIRE_MINUTES")
    tz: str = Field(default="Asia/Kolkata", alias="TZ")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    upload_dir: str = Field(default="/data/uploads", alias="UPLOAD_DIR")
    backup_dir: str = Field(default="/data/backups/primary", alias="BACKUP_DIR")
    secondary_backup_dir: str = Field(default="/data/backups/secondary", alias="SECONDARY_BACKUP_DIR")
    google_maps_api_key: str = Field(default="", alias="GOOGLE_MAPS_API_KEY")
    migrations_dir: str = Field(default="", alias="MIGRATIONS_DIR")

    @model_validator(mode="after")
    def validate_required_secrets(self) -> "Settings":
        if (not self.jwt_secret or self.jwt_secret.startswith("CHANGE_ME")) and not self.testing:
            raise ValueError("JWT_SECRET must be set to a strong secret before starting.")
        if not self.database_url:
            if not self.testing:
                raise ValueError("DATABASE_URL must be configured.")
            self.database_url = "sqlite:///:memory:"
        if not self.testing and (
            not self.postgres_password or self.postgres_password.startswith("CHANGE_ME")
        ):
            raise ValueError("POSTGRES_PASSWORD must be set before starting.")
        if not self.migrations_dir:
            docker_path = Path("/app/migrations")
            repo_path = Path(__file__).resolve().parents[2] / "db" / "migrations"
            self.migrations_dir = str(docker_path if docker_path.exists() else repo_path)
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


def reset_settings_cache() -> None:
    get_settings.cache_clear()
