# FinTrack

FinTrack is a small desktop app for recording income and expenses, reviewing
monthly totals, setting a monthly budget, and viewing expense categories in a
chart. It uses Tkinter for the interface, SQLite for local storage, and
Matplotlib for the chart.

## Run

From the project folder, install the one external dependency and start FinTrack:

```powershell
python -m pip install -r FinTrack/requirements.txt
python FinTrack/main.py
```

FinTrack creates `FinTrack/data/expenses.db` automatically, regardless of the
current working directory. The previous `expenses.db` file in the project
folder is left untouched. On first startup, its existing expense records are
imported once into FinTrack.

## Project files

- `main.py` builds the application shell and sidebar navigation.
- `database.py` creates the SQLite tables, imports old expense records, and
  reads or changes transactions and budgets.
- `transactions.py` displays, adds, edits, and deletes income and expenses.
- `dashboard.py` shows monthly totals, budget progress, recent transactions,
  and the category chart.
- `budget.py` saves and displays the monthly budget.
- `analytics.py` draws the Matplotlib category chart.
- `utils.py` contains shared categories, formatting, and input validation.
- `data/expenses.db` is created automatically when the app starts.
- `assets/icons/` is reserved for optional local icon files; navigation uses
  simple text symbols, so no extra image package is needed.


