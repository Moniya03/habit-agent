from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MONGO_URI: str = ""
    MONGO_DB_NAME: str = ""
    LOG_LEVEL: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL

    # JWT Settings
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production-please-use-a-long-random-string"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS Settings
    FRONTEND_URL: str = "http://localhost:5173"

    # OpenAI API Key for LangGraph/RL
    OPENAI_API_KEY: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
