from enum import Enum

class CapabilityCategory(str, Enum):
    LIGHTING = "lighting"
    CLIMATE = "climate"
    SWITCH = "switch"
    PHYSICAL_ACCESS = "physical_access"
    SECURITY = "security"
    ENTERTAINMENT = "entertainment"
    ANNOUNCEMENT = "announcement"
    NETWORK = "network"

class Capability(str, Enum):
    LIGHT_TURN_ON = "light.turn_on"
    LIGHT_TURN_OFF = "light.turn_off"

    CLIMATE_SET_TEMPERATURE = "climate.set_temperature"
    CLIMATE_TURN_OFF = "climate.turn_off"

    SWITCH_TURN_ON = "switch.turn_on"
    SWITCH_TURN_OFF = "switch.turn_off"

    LOCK_LOCK = "lock.lock"
    LOCK_UNLOCK = "lock.unlock"
    COVER_OPEN = "cover.open"
    COVER_CLOSE = "cover.close"

    SECURITY_ARM = "security.arm"
    SECURITY_DISARM = "security.disarm"
    CAMERA_VIEW = "camera.view"

    MEDIA_PLAY = "media.play"
    MEDIA_PAUSE = "media.pause"
    MEDIA_SET_VOLUME = "media.set_volume"

    ANNOUNCEMENT_SPEAK = "announcement.speak"

    NETWORK_CREATE_GUEST_ACCESS = "network.create_guest_access"
    NETWORK_REVOKE_GUEST_ACCESS = "network.revoke_guest_access"