from app.core.config import settings
from app.providers.base import MarketDataProvider
from app.providers.mock_provider import MockMarketDataProvider


def get_provider() -> MarketDataProvider:
    if settings.market_data_provider == "mock":
        return MockMarketDataProvider()
    raise ValueError("Unsupported market data provider")
