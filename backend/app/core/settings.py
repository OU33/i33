from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ObraGastos API"
    app_env: str = "development"
    app_debug: bool = True

    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    database_url: str = Field(
        default="postgresql+asyncpg://obragastos:obragastos@localhost:5432/obragastos"
    )
    sync_database_url: str = Field(
        default="postgresql+psycopg://obragastos:obragastos@localhost:5432/obragastos"
    )

    cors_origins: str = "http://localhost:3000"

    jwt_secret_key: str = "change-me-access"
    jwt_refresh_secret_key: str = "change-me-refresh"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 15
    refresh_token_days: int = 7
    refresh_cookie_name: str = "obragastos_refresh"
    refresh_cookie_secure: bool = False
    refresh_cookie_samesite: str = "lax"

    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "obragastos-docs"
    minio_secure: bool = False
    signed_url_expire_seconds: int = 900

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()
