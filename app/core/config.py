from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGO_URI: str = "mongodb+srv://afaqaffo17:112233445566@iotcluster.bhttif0.mongodb.net/hotel_app?retryWrites=true&w=majority"
    SECRET_KEY: str = "secretkey"
    MONGO_DB: str = "hotel_app"
    API_KEY: str = "change-me-set-X-API-Key-in-env"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    UPLOAD_DIR: str = "uploads/exams"
    EXAM_PRIMARY_SUBJECT: str = "Business Law"

    class Config:
        env_file = ".env.local"


settings = Settings()