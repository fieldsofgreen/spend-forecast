"""Command line entry point for the spend forecaster."""

import argparse

from costs.loader import load_records
from costs.report import build_summary
from costs.budget import load_budgets, compare_forecast_to_budgets


def main() -> None:
    parser = argparse.ArgumentParser(description="Forecast next month's cloud spend.")
    parser.add_argument("path", help="Path to a billing CSV export")
    parser.add_argument("--budget", type=float, default=0.0, help="Monthly budget")
    parser.add_argument(
        "--check-budget",
        action="store_true",
        help="Check projected spend against per-service budgets from a config file",
    )
    parser.add_argument(
        "--budgets-file",
        default="budgets.json",
        help="Path to budgets JSON file (service -> monthly budget)",
    )
    args = parser.parse_args()

    records = load_records(args.path)
    print(build_summary(records, args.budget))

    if args.check_budget:
        try:
            budgets = load_budgets(args.budgets_file)
        except FileNotFoundError:
            print(f"Budgets file not found: {args.budgets_file}")
            return

        results = compare_forecast_to_budgets(records, budgets)
        print('\nBudget check per service:')
        for svc, data in results.items():
            status = 'OVER' if data["over_budget"] else 'OK'
            print(
                f"- {svc}: projected={data['projection']:.2f}, budget={data['budget']:.2f}, {data['variance_percent']:+.1f}%, {status}"
            )


if __name__ == "__main__":
    main()
