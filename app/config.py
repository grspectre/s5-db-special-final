"""Конфигурация приложения."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Настройки приложения из переменных окружения."""
    
    DATABASE_URL: str = "postgresql://library_user:library_pass@localhost:5432/library_db"
    SECRET_KEY: str = "vnvfjknvkjnvkf"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

@lru_cache()
def get_settings() -> Settings:
    """Получить кешированные настройки."""
    return Settings()
