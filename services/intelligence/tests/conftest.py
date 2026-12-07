import pytest
from fastapi.testclient import TestClient
from main import app
from providers.simulation import SimulationProvider
from services.household_service import HouseholdService
import routers.household as household_router

@pytest.fixture
def simulation_provider():
    return SimulationProvider()

@pytest.fixture
def simulation_service(simulation_provider):
    return HouseholdService(
        provider = simulation_provider
    )

@pytest.fixture
def api_client(monkeypatch, simulation_service):
    monkeypatch.setattr(
        household_router,
        "household_service",
        simulation_service
    )

    with TestClient(app) as client:
        yield client