# Expense Tracker

A command-line expense tracker with CSV storage and an optional Flask web viewer.

## Features

- Add an expense (today's date is filled in for you)
- View all expenses in a numbered table
- See totals by category and a grand total
- Filter by month (`YYYY-MM`)
- Delete an expense, with confirmation
- Data is saved to `expenses.csv` after every change
- Bad input is rejected and asked again, without crashing
- Web page with a month filter and a bar chart of category totals

## How to run

You need Python 3.9 or newer.

### CLI

The CLI uses only the standard library.

```bash
python3 tracker.py
```

### Web viewer

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:5000>.

On macOS, AirPlay Receiver often uses port 5000. If so, pick another port with
`PORT=5055 python app.py` and open <http://127.0.0.1:5055>.

![Web viewer](screenshots/web.png)

### Tests

```bash
python -m unittest -v
```

The tests use a temporary file, so your data is not touched. The web tests are
skipped if Flask is not installed.

## Sample session

Choosing option 2 and then option 3, with three expenses recorded:

```
 #  Date        Category   Amount  Note
 1  2026-12-01  Food        12.50  lunch
 2  2026-12-03  Transport    3.20  bus
 3  2026-12-05  Food        25.00  groceries

Totals by category
  Food        37.50
  Transport    3.20
  -----------------
  TOTAL       40.70
```

The included `expenses.csv` holds ten demo expenses. To start empty, delete it
and it will be created again.

## Data format

`expenses.csv` sits in the project folder, next to `tracker.py`.

| Column | Example | Notes |
|--------|---------|-------|
| `date` | `2026-12-11` | `YYYY-MM-DD`, filled in automatically |
| `category` | `Food` | Title Case |
| `amount` | `12.50` | Greater than 0, two decimals |
| `note` | `lunch` | May be empty |

If the file is damaged, the program reports the problem line and stops, rather
than overwriting your data.

## Concepts used

| Concept | Where it shows up |
|---------|-------------------|
| Variables and types | amounts as float, dates as strings |
| Conditionals | menu dispatch, validation |
| Loops | main menu loop, input re-prompting, table printing |
| Functions | every feature, with docstrings |
| Lists and dictionaries | expense records, category totals |
| File I/O | `csv.DictReader` and `csv.DictWriter` |
| Error handling | `try/except ValueError`, missing file, bad menu input |
| Modules | `csv`, `datetime`, `os`, `math`, `re`, `string` |
| String formatting | f-strings with alignment, e.g. `f"{amt:>8.2f}"` |

## Architecture

The code is layered, with a light form of CQRS (Command Query Responsibility
Segregation): changing data and reading data are kept in separate modules.

```
tracker.py (CLI)                     app.py (web, read-only)
   |              \                       |
commands.py        \------------------ queries.py
add, delete                            list, filter, totals
   |      \                               |
   |       domain.py (rules)              |
   +------------- repository.py ----------+
                        |
                   expenses.csv
```

- The interfaces only prompt, print and render.
- The validation rules live in one place, `domain.py`.
- Only `repository.py` knows the data is a CSV file.
- The web viewer imports no commands, so it cannot change data.

There is one data store and no command bus or event log, which would add more
code than a program of this size can use.

## Project layout

```
tracker.py          command-line interface
app.py              Flask viewer
expense_tracker/    domain, repository, commands, queries
templates/          Flask page
test_tracker.py     unit tests
expenses.csv        demo data
screenshots/        web page screenshot
```

## Limitations and future ideas

- Expenses cannot be edited (delete and add again)
- The date is always today
- Amounts are floats and have no currency
- Only one program should change the file at a time
- Ideas: monthly budgets, sorting, exporting a summary report
