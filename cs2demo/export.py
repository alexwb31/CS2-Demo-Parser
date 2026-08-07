"""Write scoreboard records to CSV or JSON."""

import csv
import json


def to_csv(records: list[dict], path) -> None:
    """Write records (a list of flat, same-keys dicts) to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def to_json(records: list[dict], path) -> None:
    """Write records to a JSON file."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=4)