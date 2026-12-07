from datetime import datetime, timezone
from threading import Lock
import logging
from config import settings
from models.household import (
    Household,
    HouseMode,
    SyncStatus
)
from providers.base import HouseholdProvider
from exceptions.provider import (
    ProviderError,
    ProviderConnectionError,
    ProviderTimeoutError,
    ProviderAuthenticationError,
    ProviderConfigurationError,
    HouseholdUnavailableError
)
from models.provider_health import (
    ProviderHealth,
    ProviderStatus
)

logger = logging.getLogger(__name__)

class ResilientProvider(HouseholdProvider):
    def __init__(self, provider: HouseholdProvider):
        self.provider = provider
        self._cache: Household | None = None
        self._lock = Lock()
        self.last_success: datetime | None = None
        self.last_failure: datetime | None = None
        self.last_error: str | None = None
        self.consecutive_failures = 0

    def _get_cache_age(self) -> float | None:
        if self._cache is None:
            return None

        return max(
            0.0,
            (
                datetime.now(timezone.utc)
                - self._cache.last_synced
            ).total_seconds()
        )

    def _cache_is_valid(self) -> bool:
        age = self._get_cache_age()

        return (
            settings.household_cache_enabled
            and age is not None
            and age <= settings.household_cache_max_age
        )

    def _get_stale_household(self) -> Household:
        household = self._cache.model_copy(deep = True)

        household.sync_status = SyncStatus.STALE
        household.is_stale = True

        household.data_age_seconds = (
            self._get_cache_age() or 0.0
        )

        household.occupied = None
        household.mode = HouseMode.UNKNOWN

        for room in household.rooms:
            room.occupied = None

        for device in household.devices:
            device.is_stale = True
            device.available = False

            device.attributes["last_known_state"] = (
                device.state
            )

            device.state = "unknown"

        return household

    def get_household(self) -> Household:
        with self._lock:
            try:
                household = self.provider.get_household()
                self._cache = household.model_copy(deep = True)
                self.last_success = datetime.now(timezone.utc)
                self.last_error = None
                self.consecutive_failures = 0

                return household

            except ProviderError as error:
                self.last_failure = datetime.now(timezone.utc)
                self.last_error = error.code
                self.consecutive_failures += 1

                logger.warning("Household provider failure: %s", error.code)

                if isinstance(
                    error,
                    (
                        ProviderAuthenticationError,
                        ProviderConfigurationError
                    )
                ):
                    self._cache = None

                if (
                    isinstance(
                        error,
                        (
                            ProviderConnectionError,
                            ProviderTimeoutError
                        )
                    )
                    and self._cache_is_valid()
                ):
                    return self._get_stale_household()

                raise HouseholdUnavailableError("Live household information is unavailable") from error

    def get_health(self) -> ProviderHealth:
        with self._lock:
            if self.consecutive_failures > 0:
                if (
                    self._cache_is_valid()
                    and self.last_error in (
                        "PROVIDER_CONNECTION_FAILED",
                        "PROVIDER_TIMEOUT"
                    )
                ):
                    status = ProviderStatus.DEGRADED
                else:
                    status = ProviderStatus.OFFLINE
            elif self.last_success is not None:
                status = ProviderStatus.ONLINE
            else:
                status = ProviderStatus.UNKNOWN

            return ProviderHealth(
                provider = "home_assistant",
                status = status,
                last_success = self.last_success,
                last_failure = self.last_failure,
                last_error = self.last_error,
                consecutive_failures = self.consecutive_failures,
                cache_available = self._cache_is_valid(),
                cache_age_seconds = self._get_cache_age()
            )