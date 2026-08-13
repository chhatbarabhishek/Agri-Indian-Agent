"""
Baseline price forecasting using Exponential Smoothing and Moving Average.
Returns forecast + confidence + explanatory factors.
Advanced models (Prophet, XGBoost, LSTM) can replace this module later.
"""
import statistics
from datetime import datetime, timedelta, timezone
from typing import Any


def _moving_average(prices: list[float], window: int = 7) -> float:
    if len(prices) < window:
        window = max(1, len(prices))
    return sum(prices[-window:]) / window


def _exp_smoothing(prices: list[float], alpha: float = 0.3) -> float:
    """Single exponential smoothing — simple one-step forecast."""
    if not prices:
        return 0.0
    s = prices[0]
    for p in prices[1:]:
        s = alpha * p + (1 - alpha) * s
    return s


def _trend_slope(prices: list[float]) -> float:
    """Simple linear slope over the last N data points."""
    n = len(prices)
    if n < 2:
        return 0.0
    x_mean = (n - 1) / 2
    y_mean = sum(prices) / n
    num = sum((i - x_mean) * (prices[i] - y_mean) for i in range(n))
    den = sum((i - x_mean) ** 2 for i in range(n))
    return num / den if den != 0 else 0.0


def forecast_price(
    historical_prices: list[float],
    horizon_days: int = 14,
) -> dict[str, Any]:
    """
    Forecast price range for the next `horizon_days` using a hybrid
    MA + EXP smoothing baseline.

    Returns:
        {
          forecast_price_low, forecast_price_high,
          confidence, model_used, factors, forecast_date
        }
    """
    if len(historical_prices) < 3:
        # Insufficient data — return current price with low confidence
        last = historical_prices[-1] if historical_prices else 0.0
        return {
            "forecast_price_low": round(last * 0.97, 2),
            "forecast_price_high": round(last * 1.03, 2),
            "confidence": 0.40,
            "model_used": "insufficient_data_baseline",
            "factors": ["Insufficient historical data for reliable forecast"],
            "forecast_date": (datetime.now(timezone.utc) + timedelta(days=horizon_days)).isoformat(),
        }

    ma7 = _moving_average(historical_prices, 7)
    ma14 = _moving_average(historical_prices, 14)
    ema = _exp_smoothing(historical_prices)
    slope = _trend_slope(historical_prices[-30:])

    # Blend MA and EXP smoothing
    forecast_center = (ma7 * 0.4 + ema * 0.4 + ma14 * 0.2) + slope * horizon_days
    spread = max(statistics.stdev(historical_prices[-30:]) * 0.5, 50)

    forecast_low = round(forecast_center - spread, 2)
    forecast_high = round(forecast_center + spread, 2)

    # Confidence: higher with more data and lower volatility
    cv = (statistics.stdev(historical_prices) / (sum(historical_prices) / len(historical_prices))) if len(historical_prices) > 1 else 1.0
    confidence = max(0.40, min(0.90, 0.85 - cv * 0.5))

    # Build explanatory factors
    factors: list[str] = []
    if slope > 20:
        factors.append("Recent price trend is upward (+₹{:.0f}/day)".format(slope))
    elif slope < -20:
        factors.append("Recent price trend is downward (₹{:.0f}/day)".format(abs(slope)))
    else:
        factors.append("Price trend is relatively stable")

    if ma7 > ma14:
        factors.append("Short-term average is above medium-term average (bullish signal)")
    elif ma7 < ma14:
        factors.append("Short-term average is below medium-term average (bearish signal)")

    if cv > 0.05:
        factors.append("Market has moderate-to-high volatility — wider forecast range")
    else:
        factors.append("Market is relatively stable — tighter forecast range")

    return {
        "forecast_price_low": forecast_low,
        "forecast_price_high": forecast_high,
        "confidence": round(confidence, 4),
        "model_used": "ma_exp_smoothing_v1",
        "factors": factors,
        "forecast_date": (datetime.now(timezone.utc) + timedelta(days=horizon_days)).isoformat(),
    }
