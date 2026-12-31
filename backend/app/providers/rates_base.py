from abc import ABC, abstractmethod
from decimal import Decimal


class RatesProvider(ABC):
    @abstractmethod
    def fetch_rates(self, base_currency: str) -> dict[str, Decimal]:
        raise NotImplementedError
