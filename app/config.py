from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./vaultshare.db"
    master_key_b64: str
    session_secret: str
    active_key_id: str = "k1"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
