
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "AutoCare AI"

    DATABASE_URL: str = "sqlite:///./autocare.db"

    FRONTEND_ORIGIN: str = "http://localhost:5173"

    GEMINI_API_KEY: SecretStr

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
