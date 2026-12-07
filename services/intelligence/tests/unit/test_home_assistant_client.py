from unittest.mock import patch
import httpx
import pytest
from clients.home_assistant import HomeAssistantClient
from exceptions.provider import (
    ProviderConnectionError,
    ProviderTimeoutError,
    ProviderAuthenticationError,
    ProviderConfigurationError,
    ProviderResponseError
)

@pytest.fixture
def client():
    client = HomeAssistantClient()

    client.token = "test-token"
    client.base_url = "http://homeassistant.test"
    client.timeout = 1

    return client

def test_successful_connection(client):
    request = httpx.Request(
        "GET",
        f"{client.base_url}/api/"
    )

    response = httpx.Response(
        200,
        json = { "message": "API running."},
        request = request
    )

    with patch(
        "httpx.Client.get",
        return_value = response
    ):
        result = client.check_connection()

    assert result["message"] == "API running."

def test_connection_failure(client):
    with patch(
        "httpx.Client.get",
        side_effect = httpx.ConnectError(
            "Connection refused"
        )
    ):
        with pytest.raises(ProviderConnectionError):
            client.check_connection()

def test_timeout(client):
    with patch(
        "httpx.Client.get",
        side_effect = httpx.ReadTimeout(
            "Request timed out"
        )
    ):
        with pytest.raises(ProviderTimeoutError):
            client.check_connection()

@pytest.mark.parametrize("status_code", [401, 403])
def test_authentication_failure(client, status_code):
    request = httpx.Request(
        "GET",
        f"{client.base_url}/api/"
    )

    response = httpx.Response(
        status_code,
        request = request
    )

    with patch(
        "httpx.Client.get",
        return_value = response
    ):
        with pytest.raises(ProviderAuthenticationError):
            client.check_connection()

def test_missing_token(client):
    client.token = ""

    with pytest.raises(ProviderConfigurationError):
        client.check_connection()

def test_invalid_json(client):
    response = httpx.Response(
        200,
        text = "Invalid JSON",
        request = httpx.Request(
            "GET",
            f"{client.base_url}/api/"
        )
    )

    with patch(
        "httpx.Client.get",
        return_value = response
    ):
        with pytest.raises(ProviderResponseError):
            client.check_connection()

def test_invalid_states_response(client):
    with patch.object(
        client,
        "_get",
        return_value = { "invalid": True }
    ):
        with pytest.raises(ProviderResponseError):
            client.get_states()

def test_invalid_entry(client):
    with patch.object(
        client,
        "_get",
        return_value = [{ "state": "on" }]
    ):
        with pytest.raises(ProviderResponseError):
            client.get_states()