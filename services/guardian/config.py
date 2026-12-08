from typing import Literal
from pydantic import model_validator
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)

class Settings(BaseSettings):
    app_name: str = "ESTATE Guardian"
    app_version: str = "0.1.0"

    app_env: Literal[
        "development",
        "testing",
        "production"
    ] = "development"

    guardian_enforcement_enabled: bool = True
    guardian_execution_enabled: bool = False

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        extra = "ignore"
    )

    @model_validator(mode = "after")
    def validate_security_configuration(self):
        if not self.guardian_enforcement_enabled:
            raise ValueError(
                "Guardian security enforcement "
                "cannot be disabled."
            )

        if self.guardian_execution_enabled:
            raise ValueError(
                "Device execution is not supported "
                "in this version of Guardian."
            )

        return self

settings = Settings()