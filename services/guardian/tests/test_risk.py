import pytest

from fastapi.testclient import TestClient

from main import app

from models.capability import Capability
from models.risk import RiskLevel

from policies.risk_registry import BASELINE_RISKS


client = TestClient(app)

ENDPOINT = "/api/v1/risk/assess"


@pytest.fixture
def valid_request():

    return {
        "requester": {
            "identity_id": "occupant.test",
            "identity_type": "occupant",
        },
        "origin": "dashboard",
        "capability": "light.turn_on",
        "target_id": "light.living_room",
        "parameters": {
            "brightness": 80,
        },
    }

def test_registry_complete():

    assert set(BASELINE_RISKS) == set(Capability)


def test_registry_immutable():

    with pytest.raises(TypeError):

        BASELINE_RISKS[
            Capability.LOCK_UNLOCK
        ] = RiskLevel.LOW


def test_security_disarm_baseline():

    assert (
            BASELINE_RISKS[Capability.SECURITY_DISARM]
            == RiskLevel.CRITICAL
    )


def test_front_door_unlock_baseline():

    assert (
            BASELINE_RISKS[Capability.LOCK_UNLOCK]
            == RiskLevel.HIGH
    )


def test_risk_registry_endpoint():

    response = client.get(
        "/api/v1/risk/registry"
    )

    assert response.status_code == 200
    assert len(response.json()) == len(Capability)

def test_lighting_baseline(valid_request):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["baseline_risk"] == RiskLevel.LOW
    assert data["baseline_risk_label"] == "low"


def test_unverified_identity_escalation(
        valid_request,
):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["final_risk"] == RiskLevel.MODERATE
    assert data["risk_escalated"] is True

    assert any(
        factor["code"] == "unverified_identity"
        for factor in data["factors"]
    )


def test_assessment_does_not_authorise(
        valid_request,
):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["authorised"] is False
    assert data["execution_permitted"] is False

    assert data["validation"]["authorised"] is False

    assert (
            data["validation"]["requester_verified"]
            is False
    )

def test_unlock_requires_approval(valid_request):

    valid_request["capability"] = "lock.unlock"
    valid_request["target_id"] = "lock.front_door"
    valid_request["parameters"] = {}

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["final_risk"] == RiskLevel.HIGH
    assert data["requires_human_approval"] is True


@pytest.mark.parametrize(
    "origin",
    ["voice", "automation"],
)
def test_sensitive_origin_escalation(
        valid_request,
        origin,
):

    valid_request["origin"] = origin

    valid_request["capability"] = "lock.unlock"
    valid_request["target_id"] = "lock.front_door"
    valid_request["parameters"] = {}

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["baseline_risk"] == RiskLevel.HIGH
    assert data["final_risk"] == RiskLevel.CRITICAL

    assert data["requires_human_approval"] is True

    assert (
            data["requires_strong_verification"]
            is True
    )


def test_security_disarm_critical(valid_request):

    valid_request["capability"] = "security.disarm"
    valid_request["target_id"] = "alarm.security"
    valid_request["parameters"] = {}

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["baseline_risk"] == RiskLevel.CRITICAL
    assert data["final_risk"] == RiskLevel.CRITICAL

@pytest.mark.parametrize(
    "temperature,expected_risk",
    [
        (16, RiskLevel.HIGH),
        (18, RiskLevel.HIGH),
        (19, RiskLevel.MODERATE),
        (23, RiskLevel.MODERATE),
        (27, RiskLevel.MODERATE),
        (28, RiskLevel.HIGH),
        (30, RiskLevel.HIGH),
    ],
)
def test_temperature_risk(
        valid_request,
        temperature,
        expected_risk,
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

    assert response.status_code == 200

    assert (
            response.json()["final_risk"]
            == expected_risk
    )


@pytest.mark.parametrize(
    "volume,expected_factor",
    [
        (30, False),
        (84, False),
        (85, True),
        (100, True),
    ],
)
def test_volume_risk(
        valid_request,
        volume,
        expected_factor,
):

    valid_request["capability"] = "media.set_volume"
    valid_request["target_id"] = "media_player.hallway"

    valid_request["parameters"] = {
        "volume": volume,
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    factors = response.json()["factors"]

    assert any(
        factor["code"] == "high_volume"
        for factor in factors
    ) == expected_factor


@pytest.mark.parametrize(
    "duration,expected_risk",
    [
        (300, RiskLevel.HIGH),
        (1440, RiskLevel.HIGH),
        (1441, RiskLevel.CRITICAL),
        (2880, RiskLevel.CRITICAL),
    ],
)
def test_guest_access_risk(
        valid_request,
        duration,
        expected_risk,
):

    valid_request["capability"] = (
        "network.create_guest_access"
    )

    valid_request["target_id"] = "network.guest"

    valid_request["parameters"] = {
        "duration_minutes": duration,
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    assert (
            response.json()["final_risk"]
            == expected_risk
    )

def test_unknown_identity_escalation(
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

    assert (
            response.json()["final_risk"]
            == RiskLevel.HIGH
    )


@pytest.mark.parametrize(
    "field",
    [
        "risk_level",
        "baseline_risk",
        "final_risk",
        "authorised",
        "requires_human_approval",
        "requester_verified",
    ],
)
def test_risk_injection_rejected(
        valid_request,
        field,
):

    valid_request[field] = 0

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_invalid_parameters_rejected(
        valid_request,
):

    valid_request["parameters"] = {
        "brightness": 999,
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_incompatible_target_rejected(
        valid_request,
):

    valid_request["target_id"] = "lock.front_door"

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_unsupported_capability_rejected(
        valid_request,
):

    valid_request["capability"] = "guardian.disable"

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_registry_modification_rejected():

    response = client.patch(
        "/api/v1/risk/registry",
        json={"risk_level": 0},
    )

    assert response.status_code == 405

from services.risk_service import RiskService

import services.risk_service as risk_module


@pytest.mark.parametrize(
    "baseline",
    list(RiskLevel),
)
def test_risk_never_decreases(
        monkeypatch,
        valid_request,
        baseline,
):

    monkeypatch.setattr(
        RiskService,
        "get_baseline_risk",
        lambda self, capability: baseline,
    )

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["final_risk"] >= data["baseline_risk"]


def test_missing_classification_fails_secure(
        monkeypatch,
        valid_request,
):

    monkeypatch.setattr(
        risk_module,
        "BASELINE_RISKS",
        {},
    )

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["final_risk"] == RiskLevel.CRITICAL

    assert data["execution_permitted"] is False

    assert any(
        factor["code"] == "unclassified_capability"
        for factor in data["factors"]
    )


def test_risk_engine_ready():

    response = client.get(
        "/api/v1/security/status"
    )

    assert response.status_code == 200

    assert response.json()["risk_engine_ready"] is True
    assert response.json()["policy_engine_ready"] is False

