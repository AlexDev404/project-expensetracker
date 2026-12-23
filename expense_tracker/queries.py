"""The read side: nothing here changes the stored data."""

from __future__ import annotations

from .repository import CsvExpenseRepository


def filter_by_month(expenses: list[dict], month: str) -> list[dict]:
    """Return expenses whose date starts with 'YYYY-MM'."""
    return [e for e in expenses if e["date"].startswith(month)]


def totals_by_category(expenses: list[dict]) -> dict:
    """Return {category: total}. Pure function, easy to test."""
    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
    # Rounding removes floating-point noise such as 0.30000000000000004.
    return {category: round(total, 2) for category, total in totals.items()}


def list_expenses(repository: CsvExpenseRepository,
                  month: str | None = None) -> list[dict]:
    """Return all stored expenses, or only those of one month."""
    expenses = repository.load()
    return filter_by_month(expenses, month) if month else expenses
