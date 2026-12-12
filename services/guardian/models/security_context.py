from enum import Enum
from uuid import UUID
from pydantic import (
    BaseModel,
    ConfigDict,
    AwareDateTime
)
from models.action import ActionOrigin
from models.identity import IdentityType

class AuthenticationMethod(str, Enum):
    BEARER_TOKEN = "bearer_token"

class AuthenticationAssurance(str, Enum):
    STANDARD = "standard"
    STRONG = "strong"

class SecurityContext(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid"
    )

    authentication_id: UUID

    identity_id: str

    identity_type: IdentityType

    credential_id: UUID

    origin: ActionOrigin

    authentication_method: AuthenticationMethod

    assurance: AuthenticationAssurance

    authentication_at: AwareDateTime

    expires_at: AwareDateTime