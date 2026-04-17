from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://mini_app:mini_app@localhost:5432/mini_app"
    celery_broker_url: str = "redis://localhost:6379/0"
    # Chords require a result backend separate from PostgreSQL; use a different Redis DB index than the broker.
    celery_result_backend: str = "redis://localhost:6379/1"
    api_title: str = "Datafuse API"
    # Comma-separated browser origins (set production front-end URLs here).
    cors_allow_origins: str = "http://localhost:3000,http://127.0.0.1:3000"


settings = Settings()
