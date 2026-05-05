from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # .env
    database_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # отсюда брать данные
    model_config = SettingsConfigDict(env_file=".env")

# один объект настроек для всего проекта
settings = Settings()