from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_env: str = Field(default="development", alias="APP_ENV")
    app_host: str = Field(default="0.0.0.0", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    api_base_url: str = Field(default="http://localhost:8000", alias="API_BASE_URL")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    database_url: str = Field(alias="DATABASE_URL")
    redis_url: str = Field(alias="REDIS_URL")

    telegram_bot_token: str = Field(alias="TELEGRAM_BOT_TOKEN")
    telegram_admin_ids: List[int] = Field(default_factory=list, alias="TELEGRAM_ADMIN_IDS")

    terabox_api_url: str = Field(alias="TERABOX_API_URL")
    terabox_api_key: str = Field(alias="TERABOX_API_KEY")

    celery_broker_url: str = Field(alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(alias="CELERY_RESULT_BACKEND")

    payment_stripe_secret: str = Field(alias="PAYMENT_STRIPE_SECRET")
    payment_stripe_webhook_secret: str = Field(alias="PAYMENT_STRIPE_WEBHOOK_SECRET")
    payment_crypto_api_key: str = Field(alias="PAYMENT_CRYPTO_API_KEY")

    free_daily_limit: int = Field(default=3, alias="FREE_DAILY_LIMIT")
    free_max_file_mb: int = Field(default=500, alias="FREE_MAX_FILE_MB")
    premium_daily_limit: int = Field(default=999, alias="PREMIUM_DAILY_LIMIT")
    telegram_upload_max_mb: int = Field(default=1900, alias="TELEGRAM_UPLOAD_MAX_MB")


settings = Settings()
