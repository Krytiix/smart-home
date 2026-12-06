from abc import ABC, abstractmethod
from models.household import Household

class HouseholdProvider(ABC):
    @abstractmethod
    def get_household(self) -> Household:
        pass