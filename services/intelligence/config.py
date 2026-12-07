from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr
from typing import Literal


class Settings(BaseSettings):
    app_name: str = "ESTATE Intelligence"
    app_version: str = "0.1.0"
    app_env: str = "development"

    household_provider: Literal[
        "simulation",
        "home_assistant"
    ] = "simulation"

    home_assistant_url: str = "http://homeassistant.local:8123"
    home_assistant_token: SecretStr = SecretStr("")
    home_assistant_timeout: float = 10.0

    household_cache_enabled: bool = True
    household_cache_max_age: int = 300

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8"
    )

settings = Settings()