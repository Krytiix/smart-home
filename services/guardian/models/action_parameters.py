from pydantic import BaseModel, ConfigDict, Field

class ActionParameters(BaseModel):
    model_config = ConfigDict(
        extra = "forbid",
        frozen = True,
        strict = True,
        allow_inf_nan = False
    )

class EmptyParameters(ActionParameters):
    pass

class LightOnParameters(ActionParameters):
    brightness: int | None = Field(
        default = None,
        ge = 1,
        le = 100
    )

class TemperatureParameters(ActionParameters):
    temperature: float = Field(
        ge = 16,
        le = 30
    )

class VolumeParameters(ActionParameters):
    volume: int = Field(
        ge = 0,
        le = 100
    )

class AnnouncementParameters(ActionParameters):
    message: str = Field(
        min_length = 1,
        max_length = 500
    )

class GuestAccessParameters(ActionParameters):
    duration_minutes: int = Field(
        ge = 5,
        le = 10080
    )

class RevokeGuestAccessParameters(ActionParameters):
    access_id: str = Field(
        min_length = 1,
        max_length = 128,
        pattern = r"^[a-zA-Z0-9_-]+$"
    )