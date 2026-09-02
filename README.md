# spend-forecast

Small Python CLI that reads a cloud billing export and projects next month's
spend against a budget.

```bash
python cli.py sample_costs.csv --budget 2000
```

## Per-service budget thresholds

`budgets.json` holds a monthly budget per service:

```json
{
  "compute": 500.0,
  "storage": 200.0
}
```

Pass `--check-budget` to compare each service's projected spend against that
file (use `--budgets-file` to point at a different config):

```bash
python cli.py sample_costs.csv --budget 2000 --check-budget
```

Run the tests with `pytest`.
