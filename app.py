"""Read-only Flask viewer. It uses only the query side of the tracker."""

from __future__ import annotations

import os

from flask import Flask, render_template, request

from expense_tracker import domain, queries
from expense_tracker.repository import (DEFAULT_FILE, STORAGE_ERRORS,
                                        CsvExpenseRepository)


def create_app(repository: CsvExpenseRepository | None = None) -> Flask:
    """Build the web app around a repository."""
    app = Flask(__name__)
    repository = repository or CsvExpenseRepository(DEFAULT_FILE)

    @app.route("/")
    def index():
        """Show the expenses and category totals, optionally for one month."""
        month = request.args.get("month", "").strip()
        rows, error = [], None

        if month and not domain.is_valid_month(month):
            error = "Month must look like YYYY-MM. Showing all expenses."
            month = ""
        try:
            rows = queries.list_expenses(repository, month)
        except STORAGE_ERRORS as problem:
            error = f"Could not load the expense file: {problem}"

        totals = queries.totals_by_category(rows)
        return render_template(
            "index.html",
            rows=rows,
            totals=totals,
            grand=sum(totals.values()),
            largest=max(totals.values(), default=0),
            month=month,
            error=error,
        )

    return app


if __name__ == "__main__":
    # macOS AirPlay often holds port 5000, so allow another one to be chosen.
    create_app().run(port=int(os.environ.get("PORT", 5000)))
