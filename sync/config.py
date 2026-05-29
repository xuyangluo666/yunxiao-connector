"""
应用配置，从 .env 文件加载
"""
import os
from dotenv import load_dotenv
from pathlib import Path


# 加载 .env 文件
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)


class Settings:
    """应用配置类"""
    
    # 帮我吧系统配置（源系统）
    BANGWO8_BASE_URL: str = os.getenv("BANGWO8_BASE_URL", "https://www.bangwo8.com")
    BANGWO8_AUTHORIZATION: str = os.getenv("BANGWO8_AUTHORIZATION", "")
    BANGWO8_COOKIE: str | None = os.getenv("BANGWO8_COOKIE", None)
    
    # 帮我吧查询条件配置
    BANGWO8_FIELD_2156: str | None = os.getenv("BANGWO8_FIELD_2156", None)
    BANGWO8_FIELD_2157: str | None = os.getenv("BANGWO8_FIELD_2157", None)
    BANGWO8_QUERY_DAYS: int = int(os.getenv("BANGWO8_QUERY_DAYS", "15"))
    
    # 同步配置
    SYNC_INTERVAL_SECONDS: int = int(os.getenv("SYNC_INTERVAL_SECONDS", "300"))
    SYNC_BATCH_SIZE: int = int(os.getenv("SYNC_BATCH_SIZE", "100"))


settings = Settings()
