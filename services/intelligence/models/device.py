from enum import Enum
from typing import Any
from datetime import datetime, timezone
from pydantic import BaseModel, Field

class DeviceType(str, Enum):
    LIGHT = "light"
    SWITCH = "switch"
    SENSOR = "sensor"
    CLIMATE = "climate"
    LOCK = "lock"
    CAMERA = "camera"
    MEDIA_PLAYER = "media_player"
    COVER = "cover"
    BINARY_SENSOR = "binary_sensor"
    OTHER = "other"

class Device(BaseModel):
    id: str
    name: str
    type: DeviceType
    room_id: str | None = None
    state: str
    source: str = "simulation"
    source_entity_id: str | None = None
    is_stale: bool = False

    available: bool = True

    attributes: dict[str, Any] = Field(
        default_factory=dict
    )

    last_updated: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )