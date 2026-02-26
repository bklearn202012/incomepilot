from abc import ABC, abstractmethod
from datetime import date

from app.schemas.schemas import OptionContract


class MarketDataProvider(ABC):
    @abstractmethod
    def get_quote(self, symbol: str) -> dict:
        ...

    @abstractmethod
    def get_option_chain(self, symbol: str, as_of_date: date) -> list[OptionContract]:
        ...

    @abstractmethod
    def get_earnings_calendar(self, symbol: str) -> date | None:
        ...
