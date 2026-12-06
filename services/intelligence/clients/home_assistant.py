from typing import Any
import httpx
from config import settings


class HomeAssistantClient:
    def __init__(self):
        self.base_url = settings.home_assistant_url.rstrip("/")
        self.token = (
            settings.home_assistant_token.get_secret_value()
        )
        self.timeout = settings.home_assistant_timeout

    def _get(self, endpoint: str):
        if not self.token:
            raise ValueError("Home Assistant token is not configured.")

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/json"
        }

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

    def check_connection(self) -> dict:
        return self._get("/api/")

    def get_states(self) -> dict:
        return self._get("/api/states")

    def get_state(self, entity_id: str) -> dict:
        return self._get(f"/api/states/{entity_id}")

    def get_config(self) -> dict:
        return self._get("/api/config")

home_assistant_client = HomeAssistantClient()