from config import settings
from clients.home_assistant import home_assistant_client
from providers.base import HouseholdProvider
from providers.simulation import SimulationProvider
from providers.home_assistant import HomeAssistantProvider
from providers.resilient import ResilientProvider

def create_provider() -> HouseholdProvider:
    if settings.household_provider == "home_assistant":
        provider = HomeAssistantProvider(client = home_assistant_client)

        return ResilientProvider(provider = provider)

    return SimulationProvider()