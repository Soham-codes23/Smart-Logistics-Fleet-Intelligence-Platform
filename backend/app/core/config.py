from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import PostgresDsn
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Smart Logistics & Fleet Intelligence Platform"
    API_V1_STR: str = "/api/v1"
    
    SECRET_KEY: str = "change-this-to-a-secure-random-string-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7 # 7 days
    
    # PostgreSQL setup
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "logistics_db"
    POSTGRES_PORT: int = 5432
    
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        # Using SQLite for local development since Docker is not available
        return "sqlite+aiosqlite:///./logistics.db"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

settings = Settings()
