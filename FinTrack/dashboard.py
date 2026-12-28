from tkinter import ttk

from analytics import CategoryChart
from utils import COLORS, current_month, format_money


class DashboardPage(ttk.Frame):
    def __init__(self, parent, database):
        super().__init__(parent, style="App.TFrame", padding=22)
        self.database = database
        self.summary_labels = {}

        cards = ttk.Frame(self, style="App.TFrame")
        cards.pack(fill="x", pady=(0, 14))
        for column in range(3):
            cards.columnconfigure(column, weight=1)

        for column, (key, title, accent) in enumerate(
            (
                ("income", "MONTHLY INCOME", COLORS["green"]),
                ("expenses", "MONTHLY EXPENSES", "#f07878"),
                ("balance", "MONTHLY BALANCE", "#73b9ed"),
            )
        ):
            card = ttk.Frame(cards, style="Panel.TFrame", padding=(18, 15))
            card.grid(
                row=0,
                column=column,
                sticky="ew",
                padx=(0 if column == 0 else 7, 0 if column == 2 else 7),
            )
            ttk.Label(card, text=title, style="Muted.TLabel").pack(anchor="w")
            value = ttk.Label(
                card,
                text="₹ 0.00",
                font=("Segoe UI", 20, "bold"),
                foreground=accent,
                background=COLORS["panel"],
            )
            value.pack(anchor="w", pady=(7, 0))
            self.summary_labels[key] = value

        details = ttk.Frame(self, style="App.TFrame")
        details.pack(fill="both", expand=True)
        details.columnconfigure(0, weight=1)
        details.columnconfigure(1, weight=1)
        details.rowconfigure(1, weight=1)

        budget_panel = ttk.Frame(details, style="Panel.TFrame", padding=18)
        budget_panel.grid(row=0, column=0, sticky="ew", padx=(0, 7), pady=(0, 14))
        ttk.Label(budget_panel, text="Monthly budget", style="SectionTitle.TLabel").pack(
            anchor="w"
        )
        self.budget_detail = ttk.Label(budget_panel, style="Muted.TLabel")
        self.budget_detail.pack(anchor="w", pady=(9, 9))
        self.progress = ttk.Progressbar(
            budget_panel, maximum=100, style="Budget.Horizontal.TProgressbar"
        )
        self.progress.pack(fill="x")
        self.budget_remaining = ttk.Label(budget_panel, style="Muted.TLabel")
        self.budget_remaining.pack(anchor="w", pady=(8, 0))

        history_panel = ttk.Frame(details, style="Panel.TFrame", padding=14)
        history_panel.grid(
            row=1, column=0, sticky="nsew", padx=(0, 7), pady=(0, 0)
        )
        ttk.Label(
            history_panel, text="Recent transactions", style="SectionTitle.TLabel"
        ).pack(anchor="w", padx=4, pady=(0, 10))
        self.recent_table = ttk.Treeview(
            history_panel,
            columns=("date", "description", "type", "amount"),
            show="headings",
            height=5,
        )
        for key, label, width, anchor in (
            ("date", "Date", 95, "w"),
            ("description", "Description", 180, "w"),
            ("type", "Type", 80, "w"),
            ("amount", "Amount", 105, "e"),
        ):
            self.recent_table.heading(key, text=label)
            self.recent_table.column(key, width=width, anchor=anchor)
        self.recent_table.pack(fill="both", expand=True)

        chart_panel = ttk.Frame(details, style="Panel.TFrame", padding=14)
        chart_panel.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(7, 0))
        ttk.Label(
            chart_panel, text="Spending by category", style="SectionTitle.TLabel"
        ).pack(anchor="w", padx=4, pady=(0, 2))
        self.chart = CategoryChart(chart_panel, database)
        self.chart.pack(fill="both", expand=True, pady=(4, 0))

    def refresh(self):
        month = current_month()
        income, expenses = self.database.get_month_summary(month)
        self.summary_labels["income"].configure(text=format_money(income))
        self.summary_labels["expenses"].configure(text=format_money(expenses))
        self.summary_labels["balance"].configure(
            text=format_money(income - expenses)
        )

        budget = self.database.get_month_budget(month)
        remaining = budget - expenses
        if budget:
            percent = expenses / budget * 100
            self.budget_detail.configure(
                text="{} of {} used ({:.0f}%)".format(
                    format_money(expenses), format_money(budget), percent
                )
            )
            self.budget_remaining.configure(
                text="Remaining: {}".format(format_money(remaining))
            )
            self.progress.configure(value=min(percent, 100))
        else:
            self.budget_detail.configure(text="No budget set for this month.")
            self.budget_remaining.configure(text="Set a budget to track your spending.")
            self.progress.configure(value=0)

        for item in self.recent_table.get_children():
            self.recent_table.delete(item)
        for row in self.database.get_transactions(limit=5):
            transaction_id, transaction_type, cents, category, date_value, description = row
            self.recent_table.insert(
                "",
                "end",
                iid="recent-{}".format(transaction_id),
                values=(
                    date_value,
                    description or category,
                    transaction_type.title(),
                    ("+" if transaction_type == "income" else "-")
                    + format_money(cents),
                ),
            )
        self.chart.refresh(month)
