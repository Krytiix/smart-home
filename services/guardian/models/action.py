from datetime import datetime
from enum import Enum
from typing import Annotated
from uuid import UUID
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints
)
from models.capability import Capability
from models.identity import RequestingIdentity

class ActionOrigin(str, Enum):
    VOICE = "voice"
    DASHBOARD = "dashboard"
    MOBILE = "mobile"
    VEHICLE = "vehicle"
    AUTOMATION = "automation"
    INTELLIGENCE = "intelligence"
    SYSTEM = "system"
    API = "api"

class ActionStatus(str, Enum):
    VALIDATED = "validated"
    REJECTED = "rejected"

ParameterValue = str | int | float | bool | None

ParameterName = Annotated[
    str,
    StringConstraints(
        min_length = 1,
        max_length = 64
    )
]

class ActionRequest(BaseModel):
    model_config = ConfigDict(
        extra = "forbid",
        frozen = True,
        allow_inf_nan = False
    )

    requester: RequestingIdentity

    origin: ActionOrigin

    capability: Capability

    target_id: str = Field(
        min_length = 1,
        max_length = 128,
        pattern = r"^[a-z][a-z0-9_]*\.[a-z0-9_]+$"
    )

    parameters: dict[
        ParameterName,
        ParameterValue
    ] = Field(
        default_factory = dict,
        max_length = 10
    )

    correlation_id: UUID | None = None

class ActionValidationResult(BaseModel):
    model_config = ConfigDict(
        extra = "forbid",
        frozen = True
    )

    request_id: UUID
    correlation_id: UUID
    received_at: datetime
    status: ActionStatus
    capability: Capability
    target_id: str
    requester_verified: bool = False
    authorised: bool = False
    execution_permitted: bool = False