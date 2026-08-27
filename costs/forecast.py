"""Monthly spend forecasting."""

from typing import List

from costs.loader import CostRecord


def monthly_totals(records: List[CostRecord]) -> dict:
    """Sum spend per YYYY-MM bucket."""
    totals = {}
    for record in records:
        key = record.date.strftime("%Y-%m")
        totals[key] = totals.get(key, 0.0) + record.amount
    return totals


def forecast_next_month(records: List[CostRecord]) -> float:
    """Project next month's spend from a trailing three-month average.

    Returns a single float so callers can format or compare it directly.
    """
    totals = monthly_totals(records)
    if not totals:
        return 0.0

    recent = [totals[key] for key in sorted(totals)[-3:]]
    return sum(recent) / len(recent)


def variance_against_budget(records: List[CostRecord], budget: float) -> float:
    """Percentage over or under budget for the projected month."""
    projected = forecast_next_month(records)
    if budget == 0:
        return 0.0
    return ((projected - budget) / budget) * 100
