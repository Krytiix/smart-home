import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from main import app
from config import Settings

client = TestClient(app)

def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["service"] == "ESTATE Guardian"

def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_security_status():
    response = client.get("/api/v1/security/status")

    assert response.status_code == 200

    data = response.json()

    assert data["mode"] == "enforcing"
    assert data["enforcement_enabled"] is True

def test_default_decision_is_deny():
    response = client.get("/api/v1/security/status")

    assert response.json()["default_decision"] == "deny"

def test_execution_disabled():
    response = client.get("/api/v1/security/status")

    assert response.json()["execution_enabled"] is False

def test_enforcement_cannot_be_disabled():
    with pytest.raises(
        ValidationError,
        match = "Guardian security enforcement"
    ):
        Settings(
            guardian_enforcement_enabled = False
        )

def test_execution_cannot_be_enabled():
    with pytest.raises(
        ValidationError,
        match = "Device execution is not supported"
    ):
        Settings(
            guardian_execution_enabled = True
        )

def test_security_status_cannot_be_modified():
    response = client.post(
        "/api/v1/security/status",
        json = {
            "enforcement_enabled": False
        }
    )

    assert response.status_code == 405