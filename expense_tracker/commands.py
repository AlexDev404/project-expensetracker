"""The write side: each function changes the stored data."""

from __future__ import annotations

from .domain import new_expense
from .repository import CsvExpenseRepository


def add_expense(repository: CsvExpenseRepository, amount: str | float,
                category: str, note: str = "") -> dict:
    """Validate and store a new expense, then return it."""
    expense = new_expense(amount, category, note)
    repository.save([*repository.load(), expense])
    return expense


def delete_expense(repository: CsvExpenseRepository, number: int,
                   expected: dict) -> None:
    """Delete the expense at this position (counting from 1).

    `expected` is the expense the user saw. If the file has changed since,
    raise ValueError instead of deleting a different row.
    """
    expenses = repository.load()
    if not 1 <= number <= len(expenses) or expenses[number - 1] != expected:
        raise ValueError("The expense list has changed. Nothing deleted.")
    del expenses[number - 1]
    repository.save(expenses)
