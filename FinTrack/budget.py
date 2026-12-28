import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from utils import COLORS, current_month, format_money, parse_amount_to_cents


class BudgetPage(ttk.Frame):
    def __init__(self, parent, database, on_changed):
        super().__init__(parent, style="App.TFrame", padding=22)
        self.database = database
        self.on_changed = on_changed
        self.budget_var = tk.StringVar()

        panel = ttk.Frame(self, style="Panel.TFrame", padding=22)
        panel.pack(fill="x", anchor="n")
        ttk.Label(panel, text="Monthly budget", style="SectionTitle.TLabel").pack(
            anchor="w"
        )
        self.month_label = ttk.Label(panel, style="Muted.TLabel")
        self.month_label.pack(anchor="w", pady=(5, 18))

        ttk.Label(panel, text="Budget amount (₹)", style="Body.TLabel").pack(
            anchor="w"
        )
        self.budget_entry = ttk.Entry(panel, textvariable=self.budget_var, width=28)
        self.budget_entry.pack(anchor="w", fill="x", pady=(6, 11))
        ttk.Label(
            panel,
            text="Your budget is saved for this month and remains on this device.",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(0, 14))
        ttk.Button(
            panel,
            text="Save monthly budget",
            style="Accent.TButton",
            command=self.save_budget,
        ).pack(anchor="w")

        self.feedback = ttk.Label(panel, style="Muted.TLabel")
        self.feedback.pack(anchor="w", pady=(12, 0))

        overview = ttk.Frame(self, style="Panel.TFrame", padding=22)
        overview.pack(fill="x", pady=(16, 0))
        ttk.Label(overview, text="This month's progress", style="SectionTitle.TLabel").pack(
            anchor="w"
        )
        self.spending_label = ttk.Label(overview, style="Muted.TLabel")
        self.spending_label.pack(anchor="w", pady=(10, 8))
        self.progress = ttk.Progressbar(
            overview, maximum=100, style="Budget.Horizontal.TProgressbar"
        )
        self.progress.pack(fill="x")
        self.remaining_label = ttk.Label(overview, style="Muted.TLabel")
        self.remaining_label.pack(anchor="w", pady=(8, 0))

    def save_budget(self):
        try:
            amount_cents = parse_amount_to_cents(self.budget_var.get())
            self.database.set_month_budget(current_month(), amount_cents)
        except ValueError as error:
            messagebox.showerror("Invalid budget", str(error), parent=self.winfo_toplevel())
            return
        except sqlite3.Error as error:
            messagebox.showerror(
                "Could not save budget",
                "The budget could not be saved.\n\n" + str(error),
                parent=self.winfo_toplevel(),
            )
            return

        self.feedback.configure(text="Monthly budget saved.", foreground=COLORS["green"])
        self.refresh()
        self.on_changed()

    def refresh(self):
        month = current_month()
        _income, expenses = self.database.get_month_summary(month)
        budget = self.database.get_month_budget(month)
        self.month_label.configure(text=month)
        self.budget_var.set(
            "{:.2f}".format(budget / 100) if budget else ""
        )

        if budget:
            percent = expenses / budget * 100
            self.spending_label.configure(
                text="{} spent from {}".format(
                    format_money(expenses), format_money(budget)
                )
            )
            self.remaining_label.configure(
                text="Remaining: {}".format(format_money(budget - expenses))
            )
            self.progress.configure(value=min(percent, 100))
        else:
            self.spending_label.configure(
                text="{} spent so far. No budget has been set.".format(
                    format_money(expenses)
                )
            )
            self.remaining_label.configure(text="Set a budget above to see progress.")
            self.progress.configure(value=0)
