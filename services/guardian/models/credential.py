from datetime import datetime, timezone
from enum import Enum
from uuid import UUID
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    AwareDatetime,
    model_validator
)
from models.action import ActionOrigin

class CredentialStatus(str, Enum):
    ACTIVE = "active"
    REVOKED = "revoked"

class CredentialType(str, Enum):
    API_TOKEN = "api_token"

class Credential(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid"
    )

    credential_id: UUID

    identity_id: str

    credential_type: CredentialType = (
        CredentialType.API_TOKEN
    )

    token_hash: SecretStr = Field(
        exclude = True,
        repr = False
    )

    status: CredentialStatus = (
        CredentialStatus.ACTIVE
    )

    allowed_origins: frozenset[ActionOrigin]

    created_at: AwareDatetime = Field(
        default_factory = lambda: datetime.now(timezone.utc)
    )

    expires_at: AwareDatetime

    revoked_at: AwareDatetime | None = None

    @model_validator(mode = "after")
    def validate_credential(self):
        if self.expires_at <= self.created_at:
            raise ValueError("Credential expiry must be after creation.")

        if not self.allowed_origins:
            raise ValueError("Credentials require an allowed origin.")

        if (
            self.status == CredentialStatus.REVOKED
            and self.revoked_at is None
        ):
            raise ValueError("Revoked credentials require a timestamp.")

        if (
            self.status == CredentialStatus.ACTIVE
            and self.revoked_at is not None
        ):
            raise ValueError("Active credentials cannot have revocation timestamp")

        return self

    def is_active(self, now: datetime | None = None) -> bool:
        now = now or datetime.now(timezone.utc)

        return (
            self.status == CredentialStatus.ACTIVE
            and now < self.expires_at
        )