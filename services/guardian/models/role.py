from pydantic import BaseModel, ConfigDict, Field
from models.identity import IdentityType

class Role(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid"
    )

    role_id: str = Field(
        min_length = 1,
        max_length = 128,
        pattern=r"^[a-zA-Z0-9_.:-]+$"
    )

    name: str = Field(
        min_length = 1,
        max_length = 100
    )

    description: str = Field(
        min_length = 1,
        max_length = 500
    )

    allowed_identity_types: frozenset[IdentityType]

    permission_ids: frozenset[str] = Field(
        default_factory = frozenset
    )

    enabled: bool = True