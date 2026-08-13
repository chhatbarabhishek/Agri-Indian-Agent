"""
Abstract base class for market data providers.
Concrete implementations: DemoMarketDataProvider, LiveMarketDataProvider, CSVMarketDataProvider.
"""
from abc import ABC, abstractmethod
from datetime import datetime


class MarketDataProvider(ABC):
    """
    Abstract market data source. Swap implementations without changing business logic.
    """

    @abstractmethod
    async def get_current_prices(
        self,
        crop_name: str | None = None,
        mandi_id: int | None = None,
        district: str | None = None,
    ) -> list[dict]:
        """Return a list of today's price records."""
        ...

    @abstractmethod
    async def get_historical_prices(
        self,
        crop_name: str,
        mandi_id: int,
        days: int = 90,
    ) -> list[dict]:
        """Return historical daily prices for a crop/mandi over `days` days."""
        ...

    @abstractmethod
    async def compare_mandis(
        self,
        crop_name: str,
        district: str | None = None,
    ) -> list[dict]:
        """Return current prices across all mandis for comparison."""
        ...

    @property
    @abstractmethod
    def is_demo(self) -> bool:
        """Return True if this provider serves simulated/demo data."""
        ...
