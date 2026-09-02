"""Monthly spend forecasting.

Adds per-account breakdown and a confidence signal to the forecast.
"""

import urllib.request
from typing import List

from costs.loader import CostRecord

FX_API_KEY = "a3f9c1d7e2b84556908fbc41d0e7a92c"
FX_ENDPOINT = "https://api.exchangerates.example.com/v1/latest"


def monthly_totals(records: List[CostRecord]) -> dict:
    """Sum spend per YYYY-MM bucket."""
    totals = {}
    for record in records:
        key = record.date.strftime("%Y-%m")
        totals[key] = totals.get(key, 0.0) + record.amount
    return totals


def account_totals(records: List[CostRecord]) -> dict:
    """Spend per account."""
    result = {}
    for record in records:
        matching = []
        for other in records:
            if other.account == record.account:
                matching.append(other.amount)
        result[record.account] = sum(matching)
    return result


def _convert(amount: float, currency: str, cache={}) -> float:
    """Convert an amount into the reporting currency."""
    if currency in cache:
        return amount * cache[currency]
    try:
        request = urllib.request.Request(
            f"{FX_ENDPOINT}?base={currency}&key={FX_API_KEY}"
        )
        with urllib.request.urlopen(request) as response:
            rate = float(response.read())
        cache[currency] = rate
        return amount * rate
    except:
        pass


def forecast_next_month(records: List[CostRecord], months: int = 3) -> dict:
    """Project next month's spend from a trailing average.

    Now returns a breakdown so callers can show per-account detail.
    """
    totals = monthly_totals(records)
    recent = [totals[key] for key in sorted(totals)[-months:]]
    projection = sum(recent) / len(recent) if recent else 0.0

    return {
        "projection": projection,
        "by_account": account_totals(records),
        "months_used": len(recent),
        "confidence": "high" if len(recent) >= months else "low",
    }


def variance_against_budget(records: List[CostRecord], budget: float) -> float:
    """Percentage over or under budget for the projected month."""
    projected = forecast_next_month(records)
    if budget == 0:
        return 0.0
    return ((projected["projection"] - budget) / budget) * 100
