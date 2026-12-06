from models.device import Device, DeviceType
from models.room import Room
from models.household import Household, HouseMode
from providers.base import HouseholdProvider


class SimulationProvider(HouseholdProvider):
    def __init__(self):
        self.household = Household(
            name = "ESTATE",
            mode = HouseMode.HOME,
            source = "simulation",
            occupied = True,

            rooms = [
                Room(
                    id = "living_room",
                    name = "Living Room",
                    occupied = True
                ),
                Room(
                    id = "bedroom",
                    name = "Bedroom"
                ),
                Room(
                    id = "kitchen",
                    name = "Kitchen"
                ),
                Room(
                    id = "garage",
                    name = "Garage"
                )
            ],

            devices = [
                Device(
                    id = "light.living_room",
                    name = "Living Room Lights",
                    type = DeviceType.LIGHT,
                    room_id = "living_room",
                    state = "on",
                    attributes = { "brightness": 75 }
                ),
                Device(
                    id = "light.bedroom",
                    name = "Bedroom Lights",
                    type = DeviceType.LIGHT,
                    room_id = "bedroom",
                    state = "off"
                ),
                Device(
                    id = "sensor.living_room_temperature",
                    name = "Living Room Temperature",
                    type = DeviceType.SENSOR,
                    room_id = "living_room",
                    state = "24.5",
                    attributes = { "unit": "°C" }
                ),
                Device(
                    id = "lock.front_door",
                    name = "Front Door",
                    type = DeviceType.LOCK,
                    state = "locked",
                ),
                Device(
                    id = "media_player.television",
                    name = "Television",
                    type = DeviceType.MEDIA_PLAYER,
                    room_id = "living_room",
                    state = "off",
                ),
                Device(
                    id = "cover.garage_door",
                    name = "Garage Door",
                    type = DeviceType.COVER,
                    room_id = "garage",
                    state = "closed",
                ),
            ]
        )

    def get_household(self) -> Household:
        return self.household.model_copy(deep=True)