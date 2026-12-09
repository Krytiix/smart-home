from types import MappingProxyType
from typing import Mapping
from models.capability import Capability
from models.risk import RiskLevel

BASELINE_RISKS: Mapping[
    Capability,
    RiskLevel
] = MappingProxyType({
    Capability.LIGHT_TURN_ON: RiskLevel.LOW,
    Capability.LIGHT_TURN_OFF: RiskLevel.LOW,
    Capability.CLIMATE_SET_TEMPERATURE: RiskLevel.MODERATE,
    Capability.CLIMATE_TURN_OFF: RiskLevel.MODERATE,
    Capability.SWITCH_TURN_ON: RiskLevel.HIGH,
    Capability.SWITCH_TURN_OFF: RiskLevel.HIGH,
    Capability.LOCK_LOCK: RiskLevel.HIGH,
    Capability.LOCK_UNLOCK: RiskLevel.HIGH,
    Capability.COVER_OPEN: RiskLevel.HIGH,
    Capability.COVER_CLOSE: RiskLevel.HIGH,
    Capability.SECURITY_ARM: RiskLevel.HIGH,
    Capability.SECURITY_DISARM: RiskLevel.CRITICAL,
    Capability.CAMERA_VIEW: RiskLevel.HIGH,
    Capability.MEDIA_PLAY: RiskLevel.LOW,
    Capability.MEDIA_PAUSE: RiskLevel.LOW,
    Capability.MEDIA_SET_VOLUME: RiskLevel.LOW,
    Capability.ANNOUNCEMENT_SPEAK: RiskLevel.MODERATE,
    Capability.NETWORK_CREATE_GUEST_ACCESS: RiskLevel.HIGH,
    Capability.NETWORK_REVOKE_GUEST_ACCESS: RiskLevel.HIGH,
})