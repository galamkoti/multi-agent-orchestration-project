
from pydantic import field_validator,SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application configuration
    APP_NAME: str = "Multi-Agent RMG System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Required database configuration
    DATABASE_URL: str

    # LLM configuration
    LLM_PROVIDER: str = "groq"
    GROQ_API_KEY: str
    GROQ_MODEL: str = "qwen/qwen3.8-27b"
    RMG_API_KEY: SecretStr
    CORS_ORIGINS: list[str] = [
    "http://localhost:8501",
    "http://127.0.0.1:8501"
    ]
    API_BASE_URL: str = "http://127.0.0.1:8081"

    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        value = value.strip()

        if not value.startswith("postgresql+psycopg://"):
            raise ValueError(
                "DATABASE_URL must use the postgresql+psycopg scheme"
            )

        return value

    @field_validator("GROQ_API_KEY")
    @classmethod
    def validate_groq_api_key(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("GROQ_API_KEY cannot be empty")

        return value

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
