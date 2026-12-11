from types import MappingProxyType
from typing import Mapping
from pydantic import BaseModel, ConfigDict
from models.action import ActionOrigin
from models.capability import Capability
from models.identity import IdentityType

PERMISSION_REGISTRY_VERSION = "1.0.0"

class CapabilityPermission(BaseModel):
    model_config = ConfigDict(
        frozen = True,
        extra = "forbid"
    )

    capability: Capability
    allowed_identity_types: frozenset[IdentityType]
    allowed_origins: frozenset[ActionOrigin]
    requires_human_approval: bool = False
    requires_strong_verification: bool = False

OCCUPANTS_ONLY = frozenset({
    IdentityType.OCCUPANT
})

HOUSEHOLD_USERS = frozenset({
    IdentityType.OCCUPANT,
    IdentityType.GUEST
})

HOUSEHOLD_ACTORS = frozenset({
    IdentityType.OCCUPANT,
    IdentityType.GUEST,
    IdentityType.SERVICE,
    IdentityType.AUTOMATION
})

TRUSTED_ACTOR_TYPES = frozenset({
    IdentityType.OCCUPANT,
    IdentityType.SERVICE,
    IdentityType.AUTOMATION
})

ROUTINE_ORIGINS = frozenset({
    ActionOrigin.VOICE,
    ActionOrigin.DASHBOARD,
    ActionOrigin.MOBILE,
    ActionOrigin.VEHICLE,
    ActionOrigin.AUTOMATION,
    ActionOrigin.INTELLIGENCE,
    ActionOrigin.SYSTEM,
    ActionOrigin.API
})

DIRECT_USER_ORIGINS = frozenset({
    ActionOrigin.DASHBOARD,
    ActionOrigin.MOBILE
})

ANNOUNCEMENT_ORIGINS = frozenset({
    ActionOrigin.AUTOMATION,
    ActionOrigin.INTELLIGENCE,
    ActionOrigin.SYSTEM,
    ActionOrigin.DASHBOARD,
    ActionOrigin.VOICE
})

def permission(
        capability: Capability,
        identities: frozenset[IdentityType],
        origins: frozenset[ActionOrigin],
        approval: bool = False,
        strong_verification: bool = False
) -> CapabilityPermission:
    return CapabilityPermission(
        capability = capability,
        allowed_identity_types = identities,
        allowed_origins = origins,
        requires_human_approval = approval,
        requires_strong_verification = strong_verification
    )

CAPABILITY_PERMISSIONS: Mapping[
    Capability,
    CapabilityPermission
] = MappingProxyType({
    Capability.LIGHT_TURN_ON: permission(
        Capability.LIGHT_TURN_ON,
        HOUSEHOLD_ACTORS,
        ROUTINE_ORIGINS
    ),
    Capability.LIGHT_TURN_OFF: permission(
        Capability.LIGHT_TURN_OFF,
        HOUSEHOLD_ACTORS,
        ROUTINE_ORIGINS
    ),
    Capability.CLIMATE_SET_TEMPERATURE: permission(
        Capability.CLIMATE_SET_TEMPERATURE,
        HOUSEHOLD_ACTORS,
        ROUTINE_ORIGINS
    ),
    Capability.CLIMATE_TURN_OFF: permission(
        Capability.CLIMATE_TURN_OFF,
        TRUSTED_ACTOR_TYPES,
        ROUTINE_ORIGINS
    ),
    Capability.SWITCH_TURN_ON: permission(
        Capability.SWITCH_TURN_ON,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True
    ),
    Capability.SWITCH_TURN_OFF: permission(
        Capability.SWITCH_TURN_OFF,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True
    ),
    Capability.LOCK_LOCK: permission(
        Capability.LOCK_LOCK,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True
    ),
    Capability.LOCK_UNLOCK: permission(
        Capability.LOCK_UNLOCK,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True,
        strong_verification = True
    ),
    Capability.COVER_OPEN: permission(
        Capability.COVER_OPEN,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True
    ),
    Capability.COVER_CLOSE: permission(
        Capability.COVER_CLOSE,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True
    ),
    Capability.SECURITY_ARM: permission(
        Capability.SECURITY_ARM,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True
    ),
    Capability.SECURITY_DISARM: permission(
        Capability.SECURITY_DISARM,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True,
        strong_verification = True
    ),
    Capability.CAMERA_VIEW: permission(
        Capability.CAMERA_VIEW,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True
    ),
    Capability.MEDIA_PLAY: permission(
        Capability.MEDIA_PLAY,
        HOUSEHOLD_ACTORS,
        ROUTINE_ORIGINS
    ),
    Capability.MEDIA_PAUSE: permission(
        Capability.MEDIA_PAUSE,
        HOUSEHOLD_ACTORS,
        ROUTINE_ORIGINS
    ),
    Capability.MEDIA_SET_VOLUME: permission(
        Capability.MEDIA_SET_VOLUME,
        HOUSEHOLD_ACTORS,
        ROUTINE_ORIGINS
    ),
    Capability.ANNOUNCEMENT_SPEAK: permission(
        Capability.ANNOUNCEMENT_SPEAK,
        TRUSTED_ACTOR_TYPES,
        ANNOUNCEMENT_ORIGINS
    ),
    Capability.NETWORK_CREATE_GUEST_ACCESS: permission(
        Capability.NETWORK_CREATE_GUEST_ACCESS,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True
    ),
    Capability.NETWORK_REVOKE_GUEST_ACCESS: permission(
        Capability.NETWORK_REVOKE_GUEST_ACCESS,
        OCCUPANTS_ONLY,
        DIRECT_USER_ORIGINS,
        approval = True,
    )
})