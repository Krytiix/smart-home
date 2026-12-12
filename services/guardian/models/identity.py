from datetime import datetime, timezone
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field, AwareDatetime, model_validator

class IdentityType(str, Enum):
    OCCUPANT = "occupant"
    GUEST = "guest"
    SERVICE = "service"
    AUTOMATION = "automation"
    UNKNOWN = "unknown"

class IdentityStatus(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    REVOKED = "revoked"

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

class Identity(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid",
    )

    identity_id: str = Field(
        min_length=1,
        max_length=128,
        pattern=r"^[a-zA-Z0-9_.:-]+$",
    )

    display_name: str = Field(
        min_length = 1,
        max_length = 100
    )

    identity_type: IdentityType

    status: IdentityStatus = IdentityStatus.ACTIVE

    role_ids: frozenset[str] = Field(
        default_factory = frozenset
    )

    created_at: AwareDatetime = Field(
        default_factory = lambda: datetime.now(timezone.utc)
    )

    expires_at: AwareDatetime | None = None

    @model_validator(mode = "after")
    def validate_identity(self):
        if self.identity_type == IdentityType.UNKNOWN:
            raise ValueError("Unknown identities cannot be registered.")

        if (
            self.identity_type == IdentityType.GUEST
            and self.expires_at is None
        ):
            raise ValueError("Guest identities require an expiry date.")

        if (
            self.expires_at is not None
            and self.expires_at <= self.created_at
        ):
            raise ValueError("Identity expirt must be after creation.")

        return self

    def is_active(self, now: datetime | None = None) -> bool:
        now = now or datetime.now(timezone.utc)

        if self.status != IdentityStatus.ACTIVE:
            return False

        if (
            self.expires_at is not None
            and now >= self.expires_at
        ):
            return False

        return True