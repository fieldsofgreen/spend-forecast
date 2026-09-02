from datetime import datetime

import pytest

from costs.budget import compare_forecast_to_budgets, load_budgets
from costs.loader import CostRecord


def record(service, month, amount):
    return CostRecord(
        service=service,
        account="acct-1",
        date=datetime(2026, month, 1),
        amount=amount,
    )


def test_compare_forecast_to_budgets_over_and_under():
    records = [
        record("compute", 1, 100.0),
        record("compute", 2, 200.0),
        record("compute", 3, 300.0),
        record("storage", 2, 50.0),
        record("storage", 3, 75.0),
    ]

    budgets = {"compute": 250.0, "storage": 200.0}
    res = compare_forecast_to_budgets(records, budgets)

    # compute projection is 200 (trailing 3 months average)
    assert round(res["compute"]["projection"], 2) == 200.0
    assert res["compute"]["over_budget"] is False

    # storage only has records in Feb and Mar, so the trailing average is
    # over those 2 months: (50+75)/2 = 62.5. `forecast_next_month` averages
    # over months that actually have data, it does not zero-fill gaps.
    assert round(res["storage"]["projection"], 2) == round((50 + 75) / 2, 2)
    assert res["storage"]["over_budget"] is False


def test_compare_forecast_to_budgets_flags_overage():
    records = [
        record("compute", 1, 400.0),
        record("compute", 2, 500.0),
        record("compute", 3, 600.0),
    ]

    res = compare_forecast_to_budgets(records, {"compute": 300.0})

    assert res["compute"]["projection"] == 500.0
    assert res["compute"]["over_budget"] is True
    assert res["compute"]["variance_percent"] == pytest.approx((500.0 - 300.0) / 300.0 * 100)


def test_compare_forecast_to_budgets_ignores_services_without_records():
    records = [record("compute", 1, 100.0)]

    res = compare_forecast_to_budgets(records, {"network": 50.0})

    assert res["network"]["projection"] == 0.0
    assert res["network"]["over_budget"] is False


def test_compare_forecast_to_budgets_zero_budget_has_no_variance():
    records = [record("compute", 1, 100.0)]

    res = compare_forecast_to_budgets(records, {"compute": 0.0})

    assert res["compute"]["variance_percent"] == 0.0


def test_load_budgets_reads_service_to_amount_mapping(tmp_path):
    budgets_file = tmp_path / "budgets.json"
    budgets_file.write_text('{"compute": 500.0, "storage": 200.0}')

    assert load_budgets(str(budgets_file)) == {"compute": 500.0, "storage": 200.0}


def test_load_budgets_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load_budgets("does/not/exist.json")
