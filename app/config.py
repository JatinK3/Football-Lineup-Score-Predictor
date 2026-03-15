from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    DATABASE_URL: str = Field(min_length=1)
    GROQ_API_KEY: str = Field(min_length=1)
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_TEMPERATURE: float = Field(default=0.3, ge=0.3, le=0.5)

    APP_NAME: str = "Football Lineup Score Predictor"
    DEBUG: bool = False


settings = Settings()
