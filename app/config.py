from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    WHATSAPP_TOKEN: str
    WHATSAPP_PHONE_NUMBER_ID: str
    WHATSAPP_VERIFY_TOKEN: str
    ANTHROPIC_API_KEY: str
    DATABASE_PATH: str = "data/messages.db"

    class Config:
        env_file = ".env"


settings = Settings()
