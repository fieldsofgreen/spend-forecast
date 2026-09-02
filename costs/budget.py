"""Load per-service budgets and compare forecasts against them."""

import json
from typing import Dict, List

from costs.forecast import forecast_next_month
from costs.loader import CostRecord


def load_budgets(path: str = "budgets.json") -> Dict[str, float]:
    """Load a JSON file mapping service -> monthly budget.

    Example file contents: {"compute": 500.0, "storage": 200.0}
    """
    with open(path) as fh:
        return json.load(fh)


def compare_forecast_to_budgets(records: List[CostRecord], budgets: Dict[str, float], months: int = 3) -> Dict[str, Dict]:
    """Return per-service comparison between projected spend and budget.

    The returned dict maps each service in `budgets` to a dict with keys:
    - projection: projected next-month spend (float)
    - budget: configured budget (float)
    - variance_percent: percent over/under relative to budget
    - over_budget: bool
    """
    results: Dict[str, Dict] = {}
    for service, budget in budgets.items():
        svc_records = [r for r in records if r.service == service]
        projection = forecast_next_month(svc_records, months=months)["projection"]

        if budget == 0:
            variance = 0.0
        else:
            variance = ((projection - budget) / budget) * 100

        results[service] = {
            "projection": projection,
            "budget": budget,
            "variance_percent": variance,
            "over_budget": projection > budget,
        }

    return results
