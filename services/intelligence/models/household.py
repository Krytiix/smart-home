from datetime import datetime, timezone
from enum import Enum
from pydantic import BaseModel, Field
from models.device import Device
from models.room import Room

class HouseMode(str, Enum):
    HOME = "home"
    AWAY = "away"
    SLEEP = "sleep"
    GUEST = "guest"
    CINEMA = "cinema"
    HOLIDAY = "holiday"
    DINNER_PARTY = "dinner_party"
    EMERGENCY = "emergency"
    UNKNOWN = "unknown"

class SyncStatus(str, Enum):
    LIVE = "live"
    STALE = "stale"
    SIMULATED = "simulated"

class Household(BaseModel):
    name: str
    mode: HouseMode
    source: str = "simulation"
    occupied: bool | None = None
    sync_status: SyncStatus = SyncStatus.SIMULATED
    is_stale: bool = False
    data_age_seconds: float = 0.0

    last_synced: datetime = Field(
        default_factory = lambda: datetime.now(timezone.utc)
    )

    rooms: list[Room] = Field(
        default_factory = list
    )

    devices: list[Device] = Field(
        default_factory = list
    )