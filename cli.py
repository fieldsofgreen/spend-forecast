"""Command line entry point for the spend forecaster."""

import argparse

from costs.loader import load_records
from costs.report import build_summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Forecast next month's cloud spend.")
    parser.add_argument("path", help="Path to a billing CSV export")
    parser.add_argument("--budget", type=float, default=0.0, help="Monthly budget")
    args = parser.parse_args()

    records = load_records(args.path)
    print(build_summary(records, args.budget))


if __name__ == "__main__":
    main()
