from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    master_key: str
    database_url: str = "sqlite:///./secure_share.db"
    upload_dir: str = "./uploads"

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
    )


def get_settings() -> Settings:
    """Return a fresh Settings instance (reads current environment)."""
    return Settings()
