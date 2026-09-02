from datetime import datetime

from costs.forecast import forecast_next_month, monthly_totals
from costs.loader import CostRecord


def record(month, amount):
    return CostRecord(
        service="compute",
        account="acct-1",
        date=datetime(2026, month, 1),
        amount=amount,
    )


def test_monthly_totals_buckets_by_month():
    records = [record(1, 100.0), record(1, 50.0), record(2, 200.0)]
    assert monthly_totals(records) == {"2026-01": 150.0, "2026-02": 200.0}


def test_forecast_uses_trailing_three_months():
    records = [record(1, 100.0), record(2, 200.0), record(3, 300.0)]
    assert forecast_next_month(records)["projection"] == 200.0


def test_forecast_handles_empty_input():
    assert forecast_next_month([])["projection"] == 0.0
