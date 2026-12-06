from config import settings
from clients.home_assistant import home_assistant_client
from providers.base import HouseholdProvider
from providers.simulation import SimulationProvider
from providers.home_assistant import HomeAssistantProvider

def create_provider() -> HouseholdProvider:
    if settings.household_provider == "home_assistant":
        return HomeAssistantProvider(client = home_assistant_client)

    return SimulationProvider()