"""Command-line interface: prompts and printing only.

Changes go through expense_tracker.commands and reads through
expense_tracker.queries.
"""

from __future__ import annotations

from expense_tracker import commands, domain, queries
from expense_tracker.repository import STORAGE_ERRORS, CsvExpenseRepository


def prompt_until_valid(prompt: str, parse):
    """Ask until `parse` accepts the answer, and return what it gives back."""
    while True:
        try:
            return parse(input(prompt).strip())
        except ValueError as error:
            print(error)


def get_amount() -> float:
    """Prompt until the user enters a valid positive number."""
    return prompt_until_valid("Amount: ", domain.parse_amount)


def get_month() -> str:
    """Prompt until the user enters a month written as YYYY-MM."""
    def parse(text):
        if not domain.is_valid_month(text):
            raise ValueError(
                "Please use the format YYYY-MM, for example 2026-12.")
        return text

    return prompt_until_valid("Month (YYYY-MM): ", parse)


def add_expense(repository: CsvExpenseRepository) -> None:
    """Prompt for amount, category and note, then add the expense."""
    amount = get_amount()
    category = prompt_until_valid("Category: ", domain.normalize_category)
    note = input("Note (optional): ")
    expense = commands.add_expense(repository, amount, category, note)
    print(f"Added {expense['amount']:.2f} to {expense['category']}.")


def print_table(expenses: list[dict]) -> None:
    """Print a formatted, numbered table of expenses."""
    # Widen the columns when needed so that long values stay aligned.
    cat_width = max(9, *(len(e["category"]) for e in expenses))
    amt_width = max(6, *(len(f"{e['amount']:.2f}") for e in expenses))

    print(f"{'#':>2}  {'Date':<10}  {'Category':<{cat_width}}  "
          f"{'Amount':>{amt_width}}  Note")
    for number, e in enumerate(expenses, start=1):
        print(f"{number:>2}  {e['date']:<10}  {e['category']:<{cat_width}}  "
              f"{e['amount']:>{amt_width}.2f}  {e['note']}")


def show_all(repository: CsvExpenseRepository) -> None:
    """Show every expense."""
    expenses = queries.list_expenses(repository)
    if expenses:
        print_table(expenses)
    else:
        print("No expenses yet.")


def show_totals(repository: CsvExpenseRepository) -> None:
    """Print category totals and the grand total."""
    totals = queries.totals_by_category(queries.list_expenses(repository))
    if not totals:
        print("No expenses yet.")
        return

    grand = sum(totals.values())
    name_width = max(9, *(len(category) for category in totals))
    amt_width = max(8, len(f"{grand:.2f}"))

    print("Totals by category")
    for category, total in totals.items():
        print(f"  {category:<{name_width}}{total:>{amt_width}.2f}")
    print("  " + "-" * (name_width + amt_width))
    print(f"  {'TOTAL':<{name_width}}{grand:>{amt_width}.2f}")


def show_month(repository: CsvExpenseRepository) -> None:
    """Prompt for a month and show the expenses recorded in it."""
    month = get_month()
    matches = queries.list_expenses(repository, month)
    if matches:
        print_table(matches)
    else:
        print(f"No expenses for {month}.")


def delete_expense(repository: CsvExpenseRepository) -> None:
    """Show a numbered list, ask which to delete, confirm, and delete it."""
    expenses = queries.list_expenses(repository)
    if not expenses:
        print("No expenses to delete.")
        return

    def parse(text):
        if not text:
            return None
        if text.isdecimal() and 1 <= int(text) <= len(expenses):
            return int(text)
        raise ValueError(f"Please enter a number from 1 to {len(expenses)}.")

    print_table(expenses)
    number = prompt_until_valid("Number to delete (blank to cancel): ", parse)
    if number is not None:
        e = expenses[number - 1]
        question = f"Delete {e['date']} {e['category']} {e['amount']:.2f}? (y/n): "
        if input(question).strip().lower() == "y":
            commands.delete_expense(repository, number, e)
            print("Expense deleted.")
            return
    print("Nothing deleted.")


def print_menu() -> None:
    """Print the menu options."""
    print("\n=== Expense Tracker ===")
    print("1) Add expense")
    print("2) View all expenses")
    print("3) Totals by category")
    print("4) Filter by month")
    print("5) Delete expense")
    print("6) Quit")


def main(repository: CsvExpenseRepository | None = None) -> None:
    """Check the data file, loop on the menu, and dispatch each choice."""
    repository = repository or CsvExpenseRepository()
    try:
        repository.load()  # Creates a missing file and reports a damaged one.
    except STORAGE_ERRORS as error:
        print(f"Could not load {repository.path}: {error}")
        return

    actions = {
        "1": add_expense,
        "2": show_all,
        "3": show_totals,
        "4": show_month,
        "5": delete_expense,
    }
    try:
        while True:
            print_menu()
            choice = input("Choose an option: ").strip()
            if choice == "6":
                break
            if choice not in actions:
                print("Invalid choice, try again.")
                continue
            try:
                actions[choice](repository)
            except STORAGE_ERRORS as error:
                print(f"Error: {error}")
    except (KeyboardInterrupt, EOFError):
        print()  # Ctrl+C or Ctrl+D: finish the line, then say goodbye.
    print("Goodbye!")


if __name__ == "__main__":
    main()
