from unittest.mock import Mock
import pytest
from providers.home_assistant import HomeAssistantProvider
from models.household import HouseMode

@pytest.fixture
def provider():
    return HomeAssistantProvider(
        client = Mock()
    )

@pytest.mark.parametrize(
    "entity_id,raw_state,expected_state",
    [
        (
            "input_boolean.front_door_locked",
            "on",
            "locked"
        ),
        (
                "input_boolean.front_door_locked",
                "off",
                "unlocked"
        ),
        (
                "input_boolean.garage_door_open",
                "on",
                "open"
        ),
        (
                "input_boolean.garage_door_open",
                "off",
                "closed"
        ),
        (
                "input_boolean.living_room_lights",
                "on",
                "on"
        ),
        (
                "input_boolean.living_room_lights",
                "off",
                "off"
        )
    ]
)
def test_device_state_mapping(provider, entity_id, raw_state, expected_state):
    device = provider.map_device(
        entity_id,
        {
            "state": raw_state,
            "attributes": {}
        }
    )

    assert device.state == expected_state
    assert device.available is True
    assert device.source == "home_assistant"
    assert device.source_entity_id == entity_id

@pytest.mark.parametrize(
    "state",
    ["unknown", "unavailable"]
)
def test_unavailable_device(provider, state):
    device = provider.map_device(
        "input_boolean.front_door_locked",
        { "state": state }
    )

    assert device.available is False
    assert device.state == state

@pytest.mark.parametrize(
    "raw_mode,expected_mode",
    [
        ("Home", HouseMode.HOME),
        ("Away", HouseMode.AWAY),
        ("Sleep", HouseMode.SLEEP),
        ("Cinema", HouseMode.CINEMA),
        ("Dinner Party", HouseMode.DINNER_PARTY),
        ("Invalid", HouseMode.UNKNOWN),
    ]
)
def test_house_mode_mapping(provider, raw_mode, expected_mode):
    states = {
        "input_select.house_mode": {
            "state": raw_mode
        }
    }

    assert provider.get_house_mode(states) == expected_mode

@pytest.mark.parametrize(
    "state,expected",
    [
        ("on", True),
        ("off", False),
        ("unknown", None),
        ("unknown", None)
    ]
)
def test_household_occupancy(provider, state, expected):
    states = {
        "input_boolean.house_occupied": {
            "state": state
        }
    }

    assert provider.get_occupancy(states) is expected

def test_missing_entities(provider):
    provider.client.get_states.return_value = []

    household = provider.get_household()

    assert household.mode == HouseMode.UNKNOWN
    assert household.occupied is None

    assert len(household.devices) == 10

    assert all(
        device.available is False
        for device in household.devices
    )