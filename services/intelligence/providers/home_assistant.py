from datetime import datetime, timezone
from clients.home_assistant import HomeAssistantClient
from mappings.home_assistant import ENTITY_MAPPINGS
from models.device import Device
from models.room import Room
from models.household import (
    Household,
    HouseMode,
    SyncStatus
)
from providers.base import HouseholdProvider

class HomeAssistantProvider(HouseholdProvider):
    def __init__(self, client: HomeAssistantClient):
        self.client = client

    def get_rooms(self) -> list[Room]:
        return [
            Room(id = "living_room", name = "Living Room"),
            Room(id = "bedroom", name = "Bedroom"),
            Room(id = "kitchen", name = "Kitchen"),
            Room(id = "garage", name = "Garage"),
        ]

    def get_house_mode(self, states: dict) -> HouseMode:
        entity = states.get("input_select.house_mode", {})

        raw_state = entity.get("state", "unknown")

        normalised_state = (raw_state.lower().replace(" ", "_"))

        try:
            return HouseMode(normalised_state)
        except ValueError:
            return HouseMode.UNKNOWN

    def get_occupancy(self, states: dict) -> bool | None:
        entity = states.get("input_boolean.house_occupied", {})

        state = entity.get("state")

        if state == "on":
            return True

        if state == "off":
            return False

        return None

    def map_device(self, entity_id: str, entity: dict) -> Device:
        mapping = ENTITY_MAPPINGS[entity_id]

        raw_state = entity.get("state", "unknown")
        attributes = entity.get("attributes", {})
        state_map = mapping.get("state_map", {})
        state = state_map.get(raw_state, raw_state)

        available = raw_state not in (
            "unavailable",
            "unknown"
        )

        raw_updated = entity.get("last_updated")
        last_updated = (
            datetime.fromisoformat(raw_updated)
            if raw_updated
            else datetime.now(timezone.utc)
        )

        return Device(
            id = mapping["id"],
            name = attributes.get(
                "friendly_name",
                mapping["id"]
            ),
            type = mapping["type"],
            room_id = mapping["room_id"],
            state = state,
            available = available,
            attributes = attributes,
            last_updated = last_updated,
            source = "home_assistant",
            source_entity_id = entity_id
        )

    def get_household(self) -> Household:
        raw_states = self.client.get_states()

        states = {
            entity["entity_id"]: entity
            for entity in raw_states
        }

        devices = []

        for entity_id in ENTITY_MAPPINGS:
            entity = states.get(entity_id)

            if entity is None:
                entity = { "state": "unavailable"}

            device = self.map_device(entity_id, entity)

            devices.append(device)

        return Household(
            name = "ESTATE",
            mode = self.get_house_mode(states),
            occupied = self.get_occupancy(states),
            sync_status = SyncStatus.LIVE,
            is_stale = False,
            data_age_seconds = 0.0,
            rooms = self.get_rooms(),
            devices = devices,
            source = "home_assistant",
            last_synced = datetime.now(timezone.utc)
        )