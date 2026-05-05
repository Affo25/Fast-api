from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGO_URI: str = "mongodb://localhost:27017"
    SECRET_KEY: str = "secretkey"
    MONGO_DB: str = "hotel_app"
    API_KEY: str = "change-me-set-X-API-Key-in-env"

    class Config:
        env_file = ".env"


settings = Settings()