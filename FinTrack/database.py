import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from utils import month_bounds


class FinanceDatabase:
    """Small SQLite data layer for transactions and monthly budgets."""

    def __init__(self, database_path, legacy_database_path=None):
        self.database_path = Path(database_path)
        self.legacy_database_path = (
            Path(legacy_database_path) if legacy_database_path else None
        )

    @contextmanager
    def _connection(self):
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                yield connection

    def initialize(self):
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type TEXT NOT NULL CHECK (type IN ('expense', 'income')),
                    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
                    category TEXT NOT NULL,
                    transaction_date TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT ''
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS monthly_budgets (
                    month TEXT PRIMARY KEY,
                    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0)
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS app_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )
            self._import_legacy_expenses(connection)

    def _import_legacy_expenses(self, connection):
        migration_key = "legacy_expenses_imported_v1"
        already_imported = connection.execute(
            "SELECT 1 FROM app_settings WHERE key = ?", (migration_key,)
        ).fetchone()
        if already_imported:
            return

        legacy_path = self.legacy_database_path
        if (
            legacy_path
            and legacy_path.exists()
            and legacy_path.resolve() != self.database_path.resolve()
        ):
            legacy_uri = legacy_path.resolve().as_uri() + "?mode=ro"
            with closing(sqlite3.connect(legacy_uri, uri=True)) as legacy:
                table = legacy.execute(
                    "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'expenses'"
                ).fetchone()
                if table:
                    columns = {
                        row[1]
                        for row in legacy.execute("PRAGMA table_info(expenses)")
                    }
                    required_columns = {
                        "amount_cents",
                        "category",
                        "expense_date",
                        "description",
                    }
                    if not required_columns.issubset(columns):
                        raise sqlite3.DatabaseError(
                            "The existing expenses table has an unsupported schema."
                        )

                    old_expenses = legacy.execute(
                        """
                        SELECT amount_cents, category, expense_date, description
                        FROM expenses
                        ORDER BY id
                        """
                    ).fetchall()
                    connection.executemany(
                        """
                        INSERT INTO transactions
                            (type, amount_cents, category, transaction_date, description)
                        VALUES ('expense', ?, ?, ?, ?)
                        """,
                        old_expenses,
                    )

        connection.execute(
            "INSERT INTO app_settings (key, value) VALUES (?, 'done')",
            (migration_key,),
        )

    def add_transaction(self, transaction_type, amount_cents, category, transaction_date, description):
        with self._connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO transactions
                    (type, amount_cents, category, transaction_date, description)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    transaction_type,
                    amount_cents,
                    category,
                    transaction_date,
                    description,
                ),
            )
            return cursor.lastrowid

    def update_transaction(
        self, transaction_id, transaction_type, amount_cents, category, transaction_date, description
    ):
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE transactions
                SET type = ?, amount_cents = ?, category = ?,
                    transaction_date = ?, description = ?
                WHERE id = ?
                """,
                (
                    transaction_type,
                    amount_cents,
                    category,
                    transaction_date,
                    description,
                    transaction_id,
                ),
            )
            return cursor.rowcount

    def delete_transaction(self, transaction_id):
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM transactions WHERE id = ?", (transaction_id,)
            )
            return cursor.rowcount

    def get_transaction(self, transaction_id):
        with self._connection() as connection:
            return connection.execute(
                """
                SELECT id, type, amount_cents, category, transaction_date, description
                FROM transactions
                WHERE id = ?
                """,
                (transaction_id,),
            ).fetchone()

    def get_transactions(self, limit=None):
        query = """
            SELECT id, type, amount_cents, category, transaction_date, description
            FROM transactions
            ORDER BY transaction_date DESC, id DESC
        """
        with self._connection() as connection:
            if limit is None:
                return connection.execute(query).fetchall()
            return connection.execute(query + " LIMIT ?", (limit,)).fetchall()

    def get_month_summary(self, month):
        start_date, end_date = month_bounds(month)
        with self._connection() as connection:
            result = connection.execute(
                """
                SELECT
                    COALESCE(SUM(CASE WHEN type = 'income' THEN amount_cents ELSE 0 END), 0),
                    COALESCE(SUM(CASE WHEN type = 'expense' THEN amount_cents ELSE 0 END), 0)
                FROM transactions
                WHERE transaction_date >= ? AND transaction_date < ?
                """,
                (start_date, end_date),
            ).fetchone()
            return result[0], result[1]

    def get_month_budget(self, month):
        with self._connection() as connection:
            result = connection.execute(
                "SELECT amount_cents FROM monthly_budgets WHERE month = ?",
                (month,),
            ).fetchone()
            return result[0] if result else 0

    def set_month_budget(self, month, amount_cents):
        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO monthly_budgets (month, amount_cents)
                VALUES (?, ?)
                ON CONFLICT(month) DO UPDATE SET amount_cents = excluded.amount_cents
                """,
                (month, amount_cents),
            )

    def get_category_totals(self, month):
        start_date, end_date = month_bounds(month)
        with self._connection() as connection:
            return connection.execute(
                """
                SELECT category, SUM(amount_cents) AS total_cents
                FROM transactions
                WHERE type = 'expense'
                    AND transaction_date >= ? AND transaction_date < ?
                GROUP BY category
                ORDER BY total_cents DESC, category
                """,
                (start_date, end_date),
            ).fetchall()
