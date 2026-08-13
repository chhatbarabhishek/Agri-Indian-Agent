"""
Factory function that returns the configured MarketDataProvider.
"""
from app.config.settings import get_settings
from app.services.market_data.base import MarketDataProvider
from app.services.market_data.demo import DemoMarketDataProvider


def get_market_data_provider() -> MarketDataProvider:
    settings = get_settings()
    provider_name = settings.MARKET_DATA_PROVIDER

    if provider_name == "demo":
        return DemoMarketDataProvider()

    # Live provider stub — falls back to demo if not fully configured
    if provider_name == "live":
        if not settings.AGMARKNET_API_KEY:
            import warnings
            warnings.warn(
                "MARKET_DATA_PROVIDER=live but AGMARKNET_API_KEY is not set. "
                "Falling back to DemoMarketDataProvider.",
                stacklevel=2,
            )
            return DemoMarketDataProvider()
        # Import lazily to avoid errors when not installed
        try:
            from app.services.market_data.live import LiveMarketDataProvider  # type: ignore
            return LiveMarketDataProvider()
        except ImportError:
            return DemoMarketDataProvider()

    # CSV provider stub
    if provider_name == "csv":
        try:
            from app.services.market_data.csv_provider import CSVMarketDataProvider  # type: ignore
            return CSVMarketDataProvider()
        except ImportError:
            return DemoMarketDataProvider()

    return DemoMarketDataProvider()
