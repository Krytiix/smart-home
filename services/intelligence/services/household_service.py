from models.household import Household
from models.device import Device
from models.room import Room
from providers.base import HouseholdProvider
from providers.factory import create_provider
from providers.resilient import ResilientProvider
from models.provider_health import (
    ProviderHealth,
    ProviderStatus
)
from exceptions.provider import HouseholdUnavailableError


class HouseholdService:
    def __init__(self, provider: HouseholdProvider):
        self.provider = provider

    def get_household(self) -> Household:
        return self.provider.get_household()

    def get_rooms(self) -> list[Room]:
        return self.get_household().rooms

    def get_devices(self) -> list[Device]:
        return self.get_household().devices

    def get_device(self, device_id: str) -> Device | None:
        return next(
            (
                device for device in self.get_devices()
                if device.id == device_id
            ),
            None
        )

    def get_room(self, room_id: str) -> Room | None:
        return next(
            (
                room for room in self.get_rooms()
                if room.id == room_id
            ),
            None
        )

    def get_room_devices(self, room_id: str) -> list[Device]:
        return [
            device for device in self.get_devices()
            if device.room_id == room_id
        ]

    def get_provider_health(self) -> ProviderHealth:
        if isinstance(self.provider, ResilientProvider):
            try:
                self.provider.get_household()

            except HouseholdUnavailableError:
                pass

            return self.provider.get_health()

        return ProviderHealth(
            provider = "simulation",
            status = ProviderStatus.SIMULATION
        )

household_service = HouseholdService(
    provider = create_provider()
)