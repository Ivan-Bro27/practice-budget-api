from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./budget_tracker.db"
    APP_TITLE: str = "Budget Tracker API"

    class Config:
        env_file = ".env"

settings = Settings()
