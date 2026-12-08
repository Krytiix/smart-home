from enum import Enum
from pydantic import BaseModel, ConfigDict

class PolicyCategory(str, Enum):
    AUTHORITY = "authority"
    AUTHORISATION = "authorisation"
    PRIVACY = "privacy"
    SAFETY = "safety"
    ACCOUNTABILITY = "accountability"
    RESILIENCE = "resilience"
    INTELLIGENCE = "intelligence"

class PolicyEffect(str, Enum):
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"
    REQUIRE_CONTROL = "require_control"

class Policy(BaseModel):
    model_config = ConfigDict(
        frozen=True,
        extra="forbid"
    )

    id: str
    article: int
    name: str
    description: str
    category: PolicyCategory
    effect: PolicyEffect
    mandatory: bool = True

class Constitution(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid"
    )

    name: str
    version: str
    default_effect: PolicyEffect
    policies: tuple[Policy, ...]