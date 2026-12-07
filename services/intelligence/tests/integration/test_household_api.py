from unittest.mock import Mock
from exceptions.provider import HouseholdUnavailableError
from services.household_service import HouseholdService
import routers.household as household_router

def test_household_unavailable_returns_503(api_client, monkeypatch):
    provider = Mock()

    provider.get_household.side_effect = (
        HouseholdUnavailableError(
            "Live household information is unavailable"
        )
    )

    service = HouseholdService(provider = provider)

    monkeypatch.setattr(
        household_router,
        "household_service",
        service
    )

    response = api_client.get("/api/v1/household")

    assert response.status_code == 503

    assert (
        response.json()["error"]["code"]
        == "HOUSEHOLD_UNAVAILABLE"
    )

    health_response = api_client.get("/health")

    assert health_response.status_code == 200

def test_application_health(api_client):
    response = api_client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_get_household(api_client):
    response = api_client.get("/api/v1/household")

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "ESTATE"
    assert data["source"] == "simulation"
    assert data["mode"] == "home"
    assert data["is_stale"] is False
    assert data["sync_status"] == "simulated"

def test_get_rooms(api_client):
    response = api_client.get("/api/v1/household/rooms")

    assert response.status_code == 200
    assert len(response.json()) == 4

def test_get_devices(api_client):
    response = api_client.get("/api/v1/household/devices")

    assert response.status_code == 200
    assert len(response.json()) == 6

def test_get_specific_device(api_client):
    response = api_client.get("/api/v1/household/devices/light.living_room")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == "light.living_room"
    assert data["state"] == "on"
    assert data["available"] is True

def test_get_nonexistent_device(api_client):
    response = api_client.get("api/v1/household/devices/invalid")

    assert response.status_code == 404

def test_get_room_devices(api_client):
    response = api_client.get("/api/v1/household/rooms/living_room/devices")

    assert response.status_code == 200

    devices = response.json()

    assert len(devices) == 3

    assert all(
        device["room_id"] == "living_room"
        for device in devices
    )

def test_get_nonexistent_room(api_client):
    response = api_client.get("/api/v1/household/rooms/invalid/devices")

    assert response.status_code == 404

def test_provider_health(api_client):
    response = api_client.get("/api/v1/household/health")

    assert response.status_code == 200

    data = response.json()

    assert data["provider"] == "simulation"
    assert data["status"] == "simulation"

def test_device_control_not_available(api_client):
    response = api_client.post(
        "/api/v1/household/devices/light.living_room",
        json = { "state": "off" }
    )

    assert response.status_code == 405