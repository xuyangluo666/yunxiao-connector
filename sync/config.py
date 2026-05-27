from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """应用配置，从 .env 文件加载"""

    # 源系统配置
    source_base_url: str = Field(..., alias="SOURCE_BASE_URL")
    source_api_token: str = Field(..., alias="SOURCE_API_TOKEN")
    source_api_version: str = Field("v1", alias="SOURCE_API_VERSION")

    # 目标系统配置
    target_base_url: str = Field(..., alias="TARGET_BASE_URL")
    target_api_key: str = Field(..., alias="TARGET_API_KEY")
    target_api_secret: str = Field(..., alias="TARGET_API_SECRET")

    # 同步配置
    sync_interval_minutes: int = Field(5, alias="SYNC_INTERVAL_MINUTES")
    sync_batch_size: int = Field(100, alias="SYNC_BATCH_SIZE")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()