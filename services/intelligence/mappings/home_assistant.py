from models.device import DeviceType

ENTITY_MAPPINGS = {
    "input_boolean.living_room_lights": {
        "id": "light.living_room",
        "type": DeviceType.LIGHT,
        "room_id": "living_room"
    },

    "input_boolean.bedroom_lights": {
        "id": "light.bedroom",
        "type": DeviceType.LIGHT,
        "room_id": "bedroom"
    },

    "input_boolean.kitchen_lights": {
        "id": "light.kitchen",
        "type": DeviceType.LIGHT,
        "room_id": "kitchen"
    },

    "input_number.living_room_temperature": {
        "id": "sensor.living_room_temperature",
        "type": DeviceType.SENSOR,
        "room_id": "living_room"
    },

    "input_number.target_temperature": {
        "id": "sensor.target_temperature",
        "type": DeviceType.SENSOR,
        "room_id": None
    },

    "input_boolean.front_door_locked": {
        "id": "lock.front_door",
        "type": DeviceType.LOCK,
        "room_id": None,
        "state_map": {
            "on": "locked",
            "off": "unlocked"
        }
    },

    "input_boolean.garage_door_open": {
        "id": "cover.garage_door",
        "type": DeviceType.COVER,
        "room_id": "garage",
        "state_map": {
            "on": "open",
            "off": "closed"
        }
    },

    "input_boolean.television": {
        "id": "media_player.television",
        "type": DeviceType.MEDIA_PLAYER,
        "room_id": "living_room"
    },

    "input_boolean.air_conditioning": {
        "id": "climate.air_conditioning",
        "type": DeviceType.CLIMATE,
        "room_id": None
    },

    "input_boolean.security_armed": {
        "id": "alarm.security",
        "type": DeviceType.OTHER,
        "room_id": None,
        "state_map": {
            "on": "armed",
            "off": "disarmed"
        }
    }
}