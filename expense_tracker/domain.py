"""Business rules. Nothing here reads files or talks to the user."""

from __future__ import annotations

import math
import re
import string
from datetime import date

FIELDS = ["date", "category", "amount", "note"]
MONTH_PATTERN = re.compile(r"[0-9]{4}-(0[1-9]|1[0-2])")


def parse_amount(value: str | float) -> float:
    """Return the value as a positive amount with two decimals, or raise."""
    try:
        amount = float(value)
    except ValueError:
        raise ValueError("Please enter a number.") from None
    # float() also accepts "nan" and "inf", which are not real amounts.
    if not math.isfinite(amount):
        raise ValueError("Please enter a number.")
    if round(amount, 2) <= 0:
        raise ValueError("Amount must be greater than 0.")
    return round(amount, 2)


def normalize_category(text: str) -> str:
    """Return the category in Title Case, or raise if it is blank."""
    # capwords, unlike str.title, keeps "kid's" from becoming "Kid'S".
    category = string.capwords(text)
    if not category:
        raise ValueError("Category cannot be blank.")
    return category


def is_valid_month(month: str) -> bool:
    """Return True if the text is a month written as YYYY-MM."""
    return MONTH_PATTERN.fullmatch(month) is not None


def new_expense(amount: str | float, category: str, note: str = "") -> dict:
    """Build a valid expense dated today."""
    return {
        "date": date.today().isoformat(),
        "category": normalize_category(category),
        "amount": parse_amount(amount),
        "note": note.strip(),
    }
