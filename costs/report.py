"""Format forecasts for the CLI."""

from typing import List

from costs.forecast import forecast_next_month, variance_against_budget
from costs.loader import CostRecord, accounts


def format_currency(value: float) -> str:
    return f"${value:,.2f}"


def build_summary(records: List[CostRecord], budget: float) -> str:
    """Human-readable summary of next month's projected spend."""
    projection = forecast_next_month(records)["projection"]
    variance = variance_against_budget(records, budget)

    lines = [
        f"Accounts in scope: {len(accounts(records))}",
        f"Projected spend:   {format_currency(projection)}",
        f"Budget:            {format_currency(budget)}",
        f"Variance:          {variance:+.1f}%",
    ]

    if projection > budget:
        overage = projection - budget
        lines.append(f"WARNING: projected overage of {format_currency(overage)}")

    return "\n".join(lines)
