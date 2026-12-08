import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from main import app
from models.policy import PolicyEffect
from policies.constitution import CONSTITUTION
from services.policy_service import PolicyService


client = TestClient(app)


def test_constitution_loaded():

    assert CONSTITUTION.name == (
        "ESTATE Security Constitution"
    )

    assert CONSTITUTION.version == "1.0.0"


def test_constitution_default_deny():

    assert CONSTITUTION.default_effect == PolicyEffect.DENY


def test_policy_count():

    assert len(CONSTITUTION.policies) == 32


def test_unique_policy_ids():

    ids = [
        policy.id
        for policy in CONSTITUTION.policies
    ]

    assert len(ids) == len(set(ids))


def test_all_policies_mandatory():

    assert all(
        policy.mandatory
        for policy in CONSTITUTION.policies
    )


def test_all_articles_present():

    articles = {
        policy.article
        for policy in CONSTITUTION.policies
    }

    assert articles == set(range(1, 11))


def test_constitution_immutable():

    with pytest.raises(ValidationError):
        CONSTITUTION.version = "2.0.0"


def test_policy_immutable():

    policy = CONSTITUTION.policies[0]

    with pytest.raises(ValidationError):
        policy.mandatory = False


def test_policy_collection_immutable():

    assert isinstance(CONSTITUTION.policies, tuple)

    with pytest.raises(AttributeError):
        CONSTITUTION.policies.append(
            CONSTITUTION.policies[0]
        )


def test_constitution_endpoint():

    response = client.get(
        "/api/v1/security/constitution"
    )

    assert response.status_code == 200
    assert len(response.json()["policies"]) == 32


def test_privacy_policy_filter():

    response = client.get(
        "/api/v1/security/policies?category=privacy"
    )

    assert response.status_code == 200

    policies = response.json()

    assert len(policies) == 10

    assert all(
        policy["category"] == "privacy"
        for policy in policies
    )


def test_approval_policy_filter():

    response = client.get(
        "/api/v1/security/policies"
        "?effect=require_approval"
    )

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_get_individual_policy():

    response = client.get(
        "/api/v1/security/policies/EST-011"
    )

    assert response.status_code == 200
    assert response.json()["id"] == "EST-011"


def test_unknown_policy():

    response = client.get(
        "/api/v1/security/policies/EST-999"
    )

    assert response.status_code == 404


def test_invalid_policy_category():

    response = client.get(
        "/api/v1/security/policies?category=invalid"
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "method",
    ["POST", "PUT", "PATCH", "DELETE"],
)
def test_policy_modification_not_supported(method):

    response = client.request(
        method,
        "/api/v1/security/policies/EST-011",
    )

    assert response.status_code == 405


def test_integrity_hash_deterministic():

    service = PolicyService(CONSTITUTION)

    first_hash = service.get_integrity_hash()
    second_hash = service.get_integrity_hash()

    assert first_hash == second_hash
    assert len(first_hash) == 64


def test_integrity_hash_detects_changes():

    original_service = PolicyService(CONSTITUTION)

    modified_constitution = CONSTITUTION.model_copy(
        update={"version": "2.0.0"}
    )

    modified_service = PolicyService(
        modified_constitution
    )

    assert (
            original_service.get_integrity_hash()
            != modified_service.get_integrity_hash()
    )


def test_integrity_endpoint():

    response = client.get(
        "/api/v1/security/constitution/integrity"
    )

    assert response.status_code == 200
    assert response.json()["algorithm"] == "SHA-256"
    assert response.json()["policy_count"] == 32
    assert len(response.json()["hash"]) == 64


def test_security_status_constitution():

    response = client.get(
        "/api/v1/security/status"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["constitution_loaded"] is True
    assert data["constitution_version"] == "1.0.0"
    assert data["policy_count"] == 32
    assert data["execution_enabled"] is False
    assert data["policy_engine_ready"] is False