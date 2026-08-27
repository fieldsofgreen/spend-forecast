"""Load cloud spend records from a CSV export."""

import csv
from datetime import datetime
from typing import List, NamedTuple


class CostRecord(NamedTuple):
    service: str
    account: str
    date: datetime
    amount: float


def load_records(path: str) -> List[CostRecord]:
    """Read a billing export into CostRecord objects."""
    records = []
    with open(path, newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            records.append(
                CostRecord(
                    service=row["service"],
                    account=row["account"],
                    date=datetime.strptime(row["date"], "%Y-%m-%d"),
                    amount=float(row["amount"]),
                )
            )
    return records


def accounts(records: List[CostRecord]) -> List[str]:
    """Distinct account identifiers, in first-seen order."""
    seen = []
    for record in records:
        if record.account not in seen:
            seen.append(record.account)
    return seen
