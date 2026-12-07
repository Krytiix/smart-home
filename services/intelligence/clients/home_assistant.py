from typing import Any
import httpx
from config import settings
from exceptions.provider import (
    ProviderConnectionError,
    ProviderTimeoutError,
    ProviderAuthenticationError,
    ProviderResponseError,
    ProviderConfigurationError
)


class HomeAssistantClient:
    def __init__(self):
        self.base_url = settings.home_assistant_url.rstrip("/")
        self.token = (
            settings.home_assistant_token.get_secret_value()
        )
        self.timeout = settings.home_assistant_timeout

    def _get(self, endpoint: str) -> Any:
        if not self.token:
            raise ProviderConfigurationError("Home Assistant token is not configured.")

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json"
        }

        try:
            with httpx.Client(
                timeout = self.timeout,
                follow_redirects = False
            ) as client:
                response = client.get(
                    f"{self.base_url}{endpoint}",
                    headers=headers
                )

                response.raise_for_status()

                return response.json()
        except httpx.TimeoutException as error:
            raise ProviderTimeoutError("Home Assistant request timed out") from error

        except httpx.HTTPStatusError as error:
            if error.response.status_code in (401, 403):
                raise ProviderAuthenticationError("Home Assistant authentication failed") from error

            raise ProviderResponseError(
                f"Home Assistant returned HTTP "
                f"{error.response.status_code}"
            ) from error

        except httpx.RequestError as error:
            raise ProviderConnectionError("Unable to connect to Home Assistant") from error

        except ValueError as error:
            raise ProviderResponseError("Home Assistant returned invalid JSON") from error

    def check_connection(self) -> dict:
        return self._get("/api/")

    def get_states(self) -> list[dict]:
        states = self._get("/api/states")

        if not isinstance(states, list):
            raise ProviderResponseError("Invalid Home Assistant state response")

        for entity in states:
            if (
                not isinstance(entity, dict)
                or not isinstance(entity.get("entity_id"), str)
                or not isinstance(entity.get("state"), str)
            ):
                raise ProviderResponseError("Invalid Home Assistant entity")

        return states

    def get_state(self, entity_id: str) -> dict:
        return self._get(f"/api/states/{entity_id}")

    def get_config(self) -> dict:
        return self._get("/api/config")

home_assistant_client = HomeAssistantClient()