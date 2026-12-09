import pytest

from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from main import app

from models.capability import Capability

from services.action_service import (
    PARAMETER_MODELS,
    TARGET_DOMAINS,
)


client = TestClient(app)

ENDPOINT = "/api/v1/actions/validate"


@pytest.fixture
def valid_request():

    return {
        "requester": {
            "identity_id": "occupant.test",
            "identity_type": "occupant",
        },
        "origin": "voice",
        "capability": "light.turn_on",
        "target_id": "light.living_room",
        "parameters": {
            "brightness": 80,
        },
    }

def test_parameter_registry_complete():

    assert set(PARAMETER_MODELS) == set(Capability)


def test_target_registry_complete():

    assert set(TARGET_DOMAINS) == set(Capability)


def test_valid_action(valid_request):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "validated"
    assert data["requester_verified"] is False
    assert data["authorised"] is False
    assert data["execution_permitted"] is False


def test_request_id_generated(valid_request):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    UUID(response.json()["request_id"])


def test_unique_request_ids(valid_request):

    first = client.post(
        ENDPOINT,
        json=valid_request,
    ).json()

    second = client.post(
        ENDPOINT,
        json=valid_request,
    ).json()

    assert first["request_id"] != second["request_id"]


def test_correlation_id_preserved(valid_request):

    correlation_id = str(uuid4())

    valid_request["correlation_id"] = correlation_id

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    assert (
            response.json()["correlation_id"]
            == correlation_id
    )

@pytest.mark.parametrize(
    "brightness",
    [0, -1, 101, 150, "80", True],
)
def test_invalid_brightness(
        valid_request,
        brightness,
):

    valid_request["parameters"] = {
        "brightness": brightness,
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_unknown_parameter(valid_request):

    valid_request["parameters"]["admin"] = True

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "temperature",
    [10, 15, 31, 100, "23"],
)
def test_invalid_temperature(
        valid_request,
        temperature,
):

    valid_request["capability"] = (
        "climate.set_temperature"
    )

    valid_request["target_id"] = (
        "climate.air_conditioning"
    )

    valid_request["parameters"] = {
        "temperature": temperature,
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_missing_temperature(valid_request):

    valid_request["capability"] = (
        "climate.set_temperature"
    )

    valid_request["target_id"] = (
        "climate.air_conditioning"
    )

    valid_request["parameters"] = {}

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422

@pytest.mark.parametrize(
    "capability",
    [
        "system.execute",
        "shell.run",
        "guardian.disable",
        "policy.delete",
        "microphone.activate",
    ],
)
def test_unsupported_capability(
        valid_request,
        capability,
):

    valid_request["capability"] = capability

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_incompatible_target(valid_request):

    valid_request["target_id"] = "lock.front_door"

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "field",
    [
        "authorised",
        "execution_permitted",
        "requester_verified",
        "risk_level",
        "approval_granted",
    ],
)
def test_privilege_injection(
        valid_request,
        field,
):

    valid_request[field] = True

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_requester_role_injection(valid_request):

    valid_request["requester"]["role"] = "admin"

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_sensitive_action_not_authorised(
        valid_request,
):

    valid_request["capability"] = "lock.unlock"
    valid_request["target_id"] = "lock.front_door"
    valid_request["parameters"] = {}

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["authorised"] is False
    assert data["execution_permitted"] is False


def test_unknown_identity_not_authorised(
        valid_request,
):

    valid_request["requester"] = {
        "identity_id": "unknown.visitor",
        "identity_type": "unknown",
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    assert response.json()["authorised"] is False


def test_invalid_origin(valid_request):

    valid_request["origin"] = "administrator"

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422

@pytest.mark.parametrize(
    "capability",
    [
        "system.execute",
        "shell.run",
        "guardian.disable",
        "policy.delete",
        "microphone.activate",
    ],
)
def test_unsupported_capability(
        valid_request,
        capability,
):

    valid_request["capability"] = capability

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_incompatible_target(valid_request):

    valid_request["target_id"] = "lock.front_door"

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "field",
    [
        "authorised",
        "execution_permitted",
        "requester_verified",
        "risk_level",
        "approval_granted",
    ],
)
def test_privilege_injection(
        valid_request,
        field,
):

    valid_request[field] = True

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_requester_role_injection(valid_request):

    valid_request["requester"]["role"] = "admin"

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_sensitive_action_not_authorised(
        valid_request,
):

    valid_request["capability"] = "lock.unlock"
    valid_request["target_id"] = "lock.front_door"
    valid_request["parameters"] = {}

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["authorised"] is False
    assert data["execution_permitted"] is False


def test_unknown_identity_not_authorised(
        valid_request,
):

    valid_request["requester"] = {
        "identity_id": "unknown.visitor",
        "identity_type": "unknown",
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    assert response.json()["authorised"] is False


def test_invalid_origin(valid_request):

    valid_request["origin"] = "administrator"

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422

def test_arrival_announcement(valid_request):

    valid_request["capability"] = (
        "announcement.speak"
    )

    valid_request["target_id"] = (
        "media_player.hallway"
    )

    valid_request["parameters"] = {
        "message": "Welcome home, Jaiden.",
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200


def test_announcement_too_long(valid_request):

    valid_request["capability"] = (
        "announcement.speak"
    )

    valid_request["target_id"] = (
        "media_player.hallway"
    )

    valid_request["parameters"] = {
        "message": "a" * 501,
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_guest_access(valid_request):

    valid_request["capability"] = (
        "network.create_guest_access"
    )

    valid_request["target_id"] = "network.guest"

    valid_request["parameters"] = {
        "duration_minutes": 300,
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200


def test_guest_access_excessive_duration(
        valid_request,
):

    valid_request["capability"] = (
        "network.create_guest_access"
    )

    valid_request["target_id"] = "network.guest"

    valid_request["parameters"] = {
        "duration_minutes": 999999,
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422

