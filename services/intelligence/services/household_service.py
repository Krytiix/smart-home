from models.household import Household
from models.device import Device
from models.room import Room
from providers.base import HouseholdProvider
from providers.factory import create_provider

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

household_service = HouseholdService(
    provider = create_provider()
)