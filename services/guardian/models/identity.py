from enum import Enum
from pydantic import BaseModel, ConfigDict, Field

class IdentityType(str, Enum):
    OCCUPANT = "occupant"
    GUEST = "guest"
    SERVICE = "service"
    AUTOMATION = "automation"
    UNKNOWN = "unknown"

class RequestingIdentity(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid",
    )

    identity_id: str = Field(
        min_length = 1,
        max_length = 128,
        pattern = r"^[a-zA-Z0-9_.:-]+$"
    )

    identity_type: IdentityType