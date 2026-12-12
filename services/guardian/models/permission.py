from enum import Enum
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator
)
from models.action import ActionOrigin
from models.capability import Capability

class PermissionEffect(str, Enum):
    ALLOW = "allow"
    DENY = "deny"

class Permission(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid"
    )

    permission_id: str = Field(
        min_length=1,
        max_length=128,
        pattern=r"^[a-zA-Z0-9_.:-]+$",
    )

    name: str = Field(
        min_length = 1,
        max_length = 100
    )

    capability: Capability

    target_ids: frozenset[str]

    allowed_origins: frozenset[ActionOrigin]

    effect: PermissionEffect = PermissionEffect.DENY

    enabled: bool = True

    @model_validator(mode = "after")
    def validate_permission(self):
        if not self.target_ids:
            raise ValueError("Permissions require explicit targets.")

        if not self.allowed_origins:
            raise ValueError("Permissions require explicit origins.")

        import re

        for target_id in self.target_ids:
            if not re.fullmatch(
                r"[a-z][a-z0-9_]*\.[a-z0-9_]+",
                target_id,
            ):
                raise ValueError("Invalid permission target.")

        return self