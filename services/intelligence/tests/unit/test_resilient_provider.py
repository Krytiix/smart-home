from datetime import datetime, timezone, timedelta
from unittest.mock import Mock

import pytest

from config import settings

from providers.resilient import ResilientProvider
from providers.simulation import SimulationProvider

from models.household import SyncStatus, HouseMode
from models.provider_health import ProviderStatus

from exceptions.provider import (
    ProviderConnectionError,
    ProviderTimeoutError,
    ProviderAuthenticationError,
    HouseholdUnavailableError
)


@pytest.fixture
def live_household():

    household = SimulationProvider().get_household()

    household.source = "home_assistant"
    household.sync_status = SyncStatus.LIVE
    household.last_synced = datetime.now(timezone.utc)

    for device in household.devices:
        device.source = "home_assistant"

    return household


@pytest.fixture
def resilient_provider(monkeypatch, live_household):

    monkeypatch.setattr(
        settings,
        "household_cache_enabled",
        True
    )

    monkeypatch.setattr(
        settings,
        "household_cache_max_age",
        300
    )

    provider = Mock()
    provider.get_household.return_value = live_household

    return ResilientProvider(provider=provider)


def test_successful_synchronisation(resilient_provider):

    household = resilient_provider.get_household()

    assert household.sync_status == SyncStatus.LIVE
    assert household.is_stale is False

    health = resilient_provider.get_health()

    assert health.status == ProviderStatus.ONLINE
    assert health.consecutive_failures == 0
    assert health.cache_available is True


@pytest.mark.parametrize(
    "error_type",
    [
        ProviderConnectionError,
        ProviderTimeoutError
    ]
)
def test_connection_loss_with_cache(
        resilient_provider,
        error_type
):

    resilient_provider.get_household()

    resilient_provider.provider.get_household.side_effect = (
        error_type("Connection failed")
    )

    household = resilient_provider.get_household()

    assert household.is_stale is True
    assert household.sync_status == SyncStatus.STALE
    assert household.source == "home_assistant"
    assert household.mode == HouseMode.UNKNOWN
    assert household.occupied is None

    assert all(
        device.state == "unknown"
        for device in household.devices
    )

    assert all(
        device.available is False
        for device in household.devices
    )

    assert (
            resilient_provider.get_health().status
            == ProviderStatus.DEGRADED
    )


def test_connection_loss_without_cache(
        resilient_provider
):

    resilient_provider.provider.get_household.side_effect = (
        ProviderConnectionError("Connection failed")
    )

    with pytest.raises(HouseholdUnavailableError):
        resilient_provider.get_household()

    assert (
            resilient_provider.get_health().status
            == ProviderStatus.OFFLINE
    )


def test_cache_expiry(resilient_provider):

    resilient_provider.get_household()

    resilient_provider._cache.last_synced = (
            datetime.now(timezone.utc)
            - timedelta(seconds=301)
    )

    resilient_provider.provider.get_household.side_effect = (
        ProviderConnectionError("Connection failed")
    )

    with pytest.raises(HouseholdUnavailableError):
        resilient_provider.get_household()

    assert (
            resilient_provider.get_health().status
            == ProviderStatus.OFFLINE
    )


def test_connection_recovery(resilient_provider):

    resilient_provider.get_household()

    resilient_provider.provider.get_household.side_effect = (
        ProviderConnectionError("Connection failed")
    )

    resilient_provider.get_household()

    resilient_provider.provider.get_household.side_effect = None

    household = resilient_provider.get_household()

    assert household.is_stale is False
    assert household.sync_status == SyncStatus.LIVE

    health = resilient_provider.get_health()

    assert health.status == ProviderStatus.ONLINE
    assert health.consecutive_failures == 0
    assert health.last_error is None


def test_authentication_failure_clears_cache(
        resilient_provider
):

    resilient_provider.get_household()

    resilient_provider.provider.get_household.side_effect = (
        ProviderAuthenticationError("Invalid token")
    )

    with pytest.raises(HouseholdUnavailableError):
        resilient_provider.get_household()

    health = resilient_provider.get_health()

    assert health.cache_available is False
    assert health.status == ProviderStatus.OFFLINE


def test_disabled_cache(
        resilient_provider,
        monkeypatch
):

    monkeypatch.setattr(
        settings,
        "household_cache_enabled",
        False
    )

    resilient_provider.get_household()

    resilient_provider.provider.get_household.side_effect = (
        ProviderConnectionError("Connection failed")
    )

    with pytest.raises(HouseholdUnavailableError):
        resilient_provider.get_household()


def test_stale_state_does_not_modify_cache(
        resilient_provider
):

    resilient_provider.get_household()

    resilient_provider.provider.get_household.side_effect = (
        ProviderConnectionError("Connection failed")
    )

    household = resilient_provider.get_household()

    stale_door = next(
        device for device in household.devices
        if device.id == "lock.front_door"
    )

    cached_door = next(
        device for device in resilient_provider._cache.devices
        if device.id == "lock.front_door"
    )

    assert stale_door.state == "unknown"

    assert (
            stale_door.attributes["last_known_state"]
            == "locked"
    )

    assert cached_door.state == "locked"
    assert cached_door.is_stale is False