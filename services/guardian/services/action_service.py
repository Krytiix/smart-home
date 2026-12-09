from datetime import datetime, timezone
from uuid import uuid4

from models.action import (
    ActionRequest,
    ActionStatus,
    ActionValidationResult
)
from models.capability import Capability
from models.action_parameters import (
    ActionParameters,
    EmptyParameters,
    LightOnParameters,
    TemperatureParameters,
    VolumeParameters,
    AnnouncementParameters,
    GuestAccessParameters,
    RevokeGuestAccessParameters
)

PARAMETER_MODELS: dict[
    Capability,
    type[ActionParameters]
] = {
    Capability.LIGHT_TURN_ON: LightOnParameters,
    Capability.LIGHT_TURN_OFF: EmptyParameters,
    Capability.CLIMATE_SET_TEMPERATURE: TemperatureParameters,
    Capability.CLIMATE_TURN_OFF: EmptyParameters,
    Capability.SWITCH_TURN_ON: EmptyParameters,
    Capability.SWITCH_TURN_OFF: EmptyParameters,
    Capability.LOCK_LOCK: EmptyParameters,
    Capability.LOCK_UNLOCK: EmptyParameters,
    Capability.COVER_OPEN: EmptyParameters,
    Capability.COVER_CLOSE: EmptyParameters,
    Capability.SECURITY_ARM: EmptyParameters,
    Capability.SECURITY_DISARM: EmptyParameters,
    Capability.CAMERA_VIEW: EmptyParameters,
    Capability.MEDIA_PLAY: EmptyParameters,
    Capability.MEDIA_PAUSE: EmptyParameters,
    Capability.MEDIA_SET_VOLUME: VolumeParameters,
    Capability.ANNOUNCEMENT_SPEAK: AnnouncementParameters,
    Capability.NETWORK_CREATE_GUEST_ACCESS: GuestAccessParameters,
    Capability.NETWORK_REVOKE_GUEST_ACCESS: RevokeGuestAccessParameters
}

TARGET_DOMAINS: dict[
    Capability,
    str
] = {
    Capability.LIGHT_TURN_ON: "light",
    Capability.LIGHT_TURN_OFF: "light",
    Capability.CLIMATE_SET_TEMPERATURE: "climate",
    Capability.CLIMATE_TURN_OFF: "climate",
    Capability.SWITCH_TURN_ON: "switch",
    Capability.SWITCH_TURN_OFF: "switch",
    Capability.LOCK_LOCK: "lock",
    Capability.LOCK_UNLOCK: "lock",
    Capability.COVER_OPEN: "cover",
    Capability.COVER_CLOSE: "cover",
    Capability.SECURITY_ARM: "alarm",
    Capability.SECURITY_DISARM: "alarm",
    Capability.CAMERA_VIEW: "camera",
    Capability.MEDIA_PLAY: "media_player",
    Capability.MEDIA_PAUSE: "media_player",
    Capability.MEDIA_SET_VOLUME: "media_player",
    Capability.ANNOUNCEMENT_SPEAK: "media_player",
    Capability.NETWORK_CREATE_GUEST_ACCESS: "network",
    Capability.NETWORK_REVOKE_GUEST_ACCESS: "network"
}

class ActionService:
    def validate_action(self, request: ActionRequest) -> ActionValidationResult:
        parameter_model = PARAMETER_MODELS.get(request.capability)

        expected_domain = TARGET_DOMAINS.get(request.capability)

        if (
            parameter_model is None
            or expected_domain is None
        ):
            raise ValueError("Unsupported capability")

        target_domain = request.target_id.split(".", 1)[0]

        if target_domain != expected_domain:
            raise ValueError(
                "Capability is incompatible "
                "with target domain"
            )

        parameter_model.model_validate(request.parameters)

        return ActionValidationResult(
            request_id = uuid4(),
            correlation_id = (
                request.correlation_id or uuid4()
            ),
            received_at = datetime.now(timezone.utc),
            status = ActionStatus.VALIDATED,
            capability = request.capability,
            target_id = request.target_id,
            requester_verified = False,
            authorised = False,
            execution_permitted = False
        )

action_service = ActionService()