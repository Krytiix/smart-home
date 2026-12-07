from datetime import datetime
from enum import Enum
from pydantic import BaseModel

class ProviderStatus(str, Enum):
    ONLINE = "online"
    DEGRADED = "degraded"
    OFFLINE = "offline"
    SIMULATION = "simulation"
    UNKNOWN = "unknown"

class ProviderHealth(BaseModel):
    provider: str
    status: ProviderStatus

    last_success: datetime | None = None
    last_failure: datetime | None = None

    last_error: str | None = None

    consecutive_failures: int = 0

    cache_available: bool = False
    cache_age_seconds: float | None = None