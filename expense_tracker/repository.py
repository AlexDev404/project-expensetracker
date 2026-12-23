"""CSV storage. This is the only module that knows about the file format."""

from __future__ import annotations

import csv
import math
import os
from pathlib import Path

from .domain import FIELDS

# The project folder, so the file is found from any working directory.
DEFAULT_FILE = Path(__file__).resolve().parent.parent / "expenses.csv"

# Everything that can go wrong while reading or writing the file.
STORAGE_ERRORS = (OSError, ValueError, csv.Error)


class CsvExpenseRepository:
    """Load and save the list of expenses in a CSV file."""

    def __init__(self, path: str | Path = DEFAULT_FILE):
        """Remember which file to use."""
        self.path = Path(path)

    def load(self) -> list[dict]:
        """Read the file into a list of dicts. Create the file if missing.

        Raise ValueError if the file is damaged. Skipping bad rows would be
        dangerous, because the next save would erase them for good.
        """
        if not self.path.exists():
            self.save([])
            return []

        expenses = []
        # "utf-8-sig" also accepts files that a spreadsheet saved with a BOM.
        with open(self.path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            # An empty file has no header at all; treat it as no expenses.
            if reader.fieldnames not in (None, FIELDS):
                raise ValueError(f"the header row must be: {','.join(FIELDS)}")
            for row in reader:
                try:
                    # A short row holds None values; a long one a None key.
                    if None in row or None in row.values():
                        raise ValueError
                    row["amount"] = float(row["amount"])
                    if not math.isfinite(row["amount"]):
                        raise ValueError
                except ValueError:
                    message = f"bad data on line {reader.line_num}"
                    raise ValueError(message) from None
                expenses.append(row)
        return expenses

    def save(self, expenses: list[dict]) -> None:
        """Write the full list back to the file."""
        # Write a temporary file first, then swap it in, so that a crash in
        # the middle of saving cannot leave a half-written data file behind.
        temp_file = self.path.with_name(self.path.name + ".tmp")
        with open(temp_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            for expense in expenses:
                amount = f"{expense['amount']:.2f}"
                writer.writerow({**expense, "amount": amount})
        os.replace(temp_file, self.path)
