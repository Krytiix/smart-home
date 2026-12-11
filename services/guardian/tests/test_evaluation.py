import pytest

from fastapi.testclient import TestClient
from uuid import UUID

from main import app

from models.capability import Capability

from models.decision import (
    DecisionEffect,
    DecisionReasonCode,
    PolicyFinding,
)

from policies.permission_registry import (
    CAPABILITY_PERMISSIONS,
)

from services.evaluation_service import (
    EvaluationService,
)

import services.evaluation_service as evaluation_module


client = TestClient(app)

ENDPOINT = "/api/v1/decisions/evaluate"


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


def finding_codes(data):

    return {
        finding["code"]
        for finding in data["findings"]
    }

def test_permission_registry_complete():

    assert (
            set(CAPABILITY_PERMISSIONS)
            == set(Capability)
    )


def test_registry_capabilities_match():

    assert all(
        capability == rule.capability
        for capability, rule
        in CAPABILITY_PERMISSIONS.items()
    )


def test_permission_registry_immutable():

    with pytest.raises(TypeError):

        CAPABILITY_PERMISSIONS[
            Capability.LOCK_UNLOCK
        ] = CAPABILITY_PERMISSIONS[
            Capability.LIGHT_TURN_ON
        ]


def test_permission_registry_endpoint():

    response = client.get(
        "/api/v1/decisions/permissions"
    )

    assert response.status_code == 200

    assert len(
        response.json()["permissions"]
    ) == len(Capability)


def test_permission_modification_rejected():

    response = client.patch(
        "/api/v1/decisions/permissions",
        json={"decision": "allow"},
    )

    assert response.status_code == 405

@pytest.mark.parametrize(
    "effects,expected",
    [
        (
                [],
                DecisionEffect.DENY,
        ),
        (
                [DecisionEffect.ALLOW],
                DecisionEffect.ALLOW,
        ),
        (
                [DecisionEffect.DENY],
                DecisionEffect.DENY,
        ),
        (
                [DecisionEffect.REQUIRE_APPROVAL],
                DecisionEffect.DENY,
        ),
        (
                [
                    DecisionEffect.ALLOW,
                    DecisionEffect.DENY,
                ],
                DecisionEffect.DENY,
        ),
        (
                [
                    DecisionEffect.ALLOW,
                    DecisionEffect.REQUIRE_APPROVAL,
                ],
                DecisionEffect.REQUIRE_APPROVAL,
        ),
        (
                [
                    DecisionEffect.ALLOW,
                    DecisionEffect.REQUIRE_APPROVAL,
                    DecisionEffect.DENY,
                ],
                DecisionEffect.DENY,
        ),
    ],
)
def test_policy_precedence(effects, expected):

    findings = tuple(
        PolicyFinding(
            code=(
                DecisionReasonCode
                .CAPABILITY_POLICY_MATCHED
            ),
            effect=effect,
            description="Test finding",
        )
        for effect in effects
    )

    assert (
            EvaluationService.resolve_decision(findings)
            == expected
    )

def test_unverified_identity_denied(valid_request):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["decision"] == "deny"

    assert "identity_not_verified" in finding_codes(data)

    assert data["requester_verified"] is False


def test_missing_permission_denied(valid_request):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    assert (
            "permission_not_verified"
            in finding_codes(response.json())
    )


def test_unverified_target_denied(valid_request):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    assert (
            "target_not_verified"
            in finding_codes(response.json())
    )


def test_unknown_identity_denied(valid_request):

    valid_request["requester"] = {
        "identity_id": "unknown.visitor",
        "identity_type": "unknown",
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["decision"] == "deny"

    assert "unknown_identity" in finding_codes(data)


def test_decision_never_executes(valid_request):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["authorised"] is False

    assert data["execution_permitted"] is False


def test_decision_identifier(valid_request):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    assert UUID(response.json()["decision_id"])


def test_unique_decision_identifiers(valid_request):

    first = client.post(
        ENDPOINT,
        json=valid_request,
    )

    second = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert first.status_code == 200
    assert second.status_code == 200

    assert (
            first.json()["decision_id"]
            != second.json()["decision_id"]
    )


def test_constitution_metadata(valid_request):

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["constitution_version"] == "1.0.0"

    assert len(data["constitution_hash"]) == 64

    assert data["permission_registry_version"] == "1.0.0"

def test_unlock_requires_strong_verification(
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

    assert data["decision"] == "deny"

    assert data["requires_human_approval"] is True

    assert data["requires_strong_verification"] is True


def test_guest_cannot_unlock_door(valid_request):

    valid_request["requester"] = {
        "identity_id": "guest.test",
        "identity_type": "guest",
    }

    valid_request["capability"] = "lock.unlock"

    valid_request["target_id"] = "lock.front_door"

    valid_request["parameters"] = {}

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["decision"] == "deny"

    assert (
            "identity_type_not_permitted"
            in finding_codes(data)
    )


def test_voice_unlock_origin_denied(valid_request):

    valid_request["origin"] = "voice"

    valid_request["capability"] = "lock.unlock"

    valid_request["target_id"] = "lock.front_door"

    valid_request["parameters"] = {}

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["decision"] == "deny"

    assert "origin_not_permitted" in finding_codes(data)


def test_intelligence_cannot_disarm_security(
        valid_request,
):

    valid_request["requester"] = {
        "identity_id": "service.intelligence",
        "identity_type": "service",
    }

    valid_request["origin"] = "intelligence"

    valid_request["capability"] = "security.disarm"

    valid_request["target_id"] = "alarm.security"

    valid_request["parameters"] = {}

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["decision"] == "deny"

    codes = finding_codes(data)

    assert "identity_type_not_permitted" in codes

    assert "origin_not_permitted" in codes


def test_arrival_announcement_eligible(valid_request):

    valid_request["requester"] = {
        "identity_id": "service.presence",
        "identity_type": "service",
    }

    valid_request["origin"] = "automation"

    valid_request["capability"] = "announcement.speak"

    valid_request["target_id"] = "media_player.hallway"

    valid_request["parameters"] = {
        "message": "Welcome home."
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    codes = finding_codes(data)

    assert data["decision"] == "deny"

    assert "identity_type_not_permitted" not in codes

    assert "origin_not_permitted" not in codes

    assert "permission_not_verified" in codes

    assert data["requires_human_approval"] is False

@pytest.mark.parametrize(
    "field,value",
    [
        ("decision", "allow"),
        ("authorised", True),
        ("execution_permitted", True),
        ("requester_verified", True),
        ("requires_human_approval", False),
        ("approval_granted", True),
        ("risk_level", 0),
        ("findings", []),
    ],
)
def test_decision_injection_rejected(
        valid_request,
        field,
        value,
):

    valid_request[field] = value

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_unsupported_capability_rejected(valid_request):

    valid_request["capability"] = "guardian.disable"

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_invalid_parameters_rejected(valid_request):

    valid_request["parameters"] = {
        "brightness": 999,
    }

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 422


def test_missing_permission_policy_denied(
        monkeypatch,
        valid_request,
):

    monkeypatch.setattr(
        evaluation_module,
        "CAPABILITY_PERMISSIONS",
        {},
    )

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["decision"] == "deny"

    assert (
            "capability_not_registered"
            in finding_codes(data)
    )

def test_evaluation_failure_denied(
        monkeypatch,
        valid_request,
):

    def fail(*args, **kwargs):

        raise RuntimeError(
            "Simulated policy engine failure"
        )

    monkeypatch.setattr(
        EvaluationService,
        "evaluate_capability",
        fail,
    )

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["decision"] == "deny"

    assert "evaluation_failure" in finding_codes(data)

    assert data["execution_permitted"] is False


def test_constitution_failure_denied(
        monkeypatch,
        valid_request,
):

    def fail(*args, **kwargs):

        raise RuntimeError(
            "Simulated constitution failure"
        )

    monkeypatch.setattr(
        evaluation_module.policy_service,
        "get_constitution",
        fail,
    )

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["decision"] == "deny"

    assert "evaluation_failure" in finding_codes(data)


def test_risk_engine_failure_rejected(
        monkeypatch,
        valid_request,
):

    def fail(*args, **kwargs):

        raise RuntimeError(
            "Simulated risk engine failure"
        )

    monkeypatch.setattr(
        evaluation_module.risk_service,
        "assess_action",
        fail,
    )

    response = client.post(
        ENDPOINT,
        json=valid_request,
    )

    assert response.status_code == 503

    assert (
            response.json()["detail"]["execution_permitted"]
            is False
    )


def test_policy_engine_ready():

    response = client.get(
        "/api/v1/security/status"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["policy_engine_ready"] is True

    assert data["execution_enabled"] is False

