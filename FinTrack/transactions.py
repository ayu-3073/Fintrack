import sqlite3
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from utils import (
    COLORS,
    EXPENSE_CATEGORIES,
    INCOME_CATEGORIES,
    format_money,
    parse_amount_to_cents,
    parse_date,
)


class TransactionsPage(ttk.Frame):
    def __init__(self, parent, database, on_changed):
        super().__init__(parent, style="App.TFrame", padding=22)
        self.database = database
        self.on_changed = on_changed
        self.editing_id = None

        self.type_var = tk.StringVar(value="Expense")
        self.amount_var = tk.StringVar()
        self.category_var = tk.StringVar(value=EXPENSE_CATEGORIES[0])
        self.date_var = tk.StringVar()
        self.description_var = tk.StringVar()

        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._build_form()
        self._build_history()
        self.reset_form()
        self.refresh()

    def _build_form(self):
        panel = ttk.Frame(self, style="Panel.TFrame", padding=18, width=275)
        panel.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        panel.grid_propagate(False)

        ttk.Label(panel, text="Transaction details", style="SectionTitle.TLabel").pack(
            anchor="w", pady=(0, 15)
        )
        ttk.Label(panel, text="Type", style="Body.TLabel").pack(anchor="w")
        self.type_box = ttk.Combobox(
            panel,
            textvariable=self.type_var,
            values=("Expense", "Income"),
            state="readonly",
        )
        self.type_box.pack(fill="x", pady=(5, 12))
        self.type_box.bind("<<ComboboxSelected>>", self._update_categories)

        ttk.Label(panel, text="Amount (₹)", style="Body.TLabel").pack(anchor="w")
        ttk.Entry(panel, textvariable=self.amount_var).pack(
            fill="x", pady=(5, 12)
        )

        ttk.Label(panel, text="Category", style="Body.TLabel").pack(anchor="w")
        self.category_box = ttk.Combobox(
            panel,
            textvariable=self.category_var,
            values=EXPENSE_CATEGORIES,
            state="readonly",
        )
        self.category_box.pack(fill="x", pady=(5, 12))

        ttk.Label(panel, text="Date (YYYY-MM-DD)", style="Body.TLabel").pack(
            anchor="w"
        )
        ttk.Entry(panel, textvariable=self.date_var).pack(
            fill="x", pady=(5, 12)
        )

        ttk.Label(panel, text="Description", style="Body.TLabel").pack(anchor="w")
        ttk.Entry(panel, textvariable=self.description_var).pack(
            fill="x", pady=(5, 16)
        )

        self.save_button = ttk.Button(
            panel,
            text="Add transaction",
            style="Accent.TButton",
            command=self.save_transaction,
        )
        self.save_button.pack(fill="x")
        self.cancel_button = ttk.Button(
            panel, text="Cancel edit", command=self.reset_form
        )
        self.cancel_button.pack(fill="x", pady=(8, 0))
        self.cancel_button.pack_forget()

        ttk.Label(
            panel,
            text="Income and expenses are stored locally in SQLite.",
            style="Muted.TLabel",
            wraplength=230,
        ).pack(anchor="w", pady=(16, 0))

    def _build_history(self):
        panel = ttk.Frame(self, style="Panel.TFrame", padding=14)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(1, weight=1)

        toolbar = ttk.Frame(panel, style="Panel.TFrame")
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        toolbar.columnconfigure(0, weight=1)
        ttk.Label(toolbar, text="Transaction history", style="SectionTitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Button(
            toolbar, text="Edit selected", command=self.edit_selected
        ).grid(row=0, column=1, padx=(6, 0))
        ttk.Button(
            toolbar,
            text="Delete selected",
            style="Danger.TButton",
            command=self.delete_selected,
        ).grid(row=0, column=2, padx=(6, 0))
        ttk.Button(toolbar, text="Refresh", command=self.refresh).grid(
            row=0, column=3, padx=(6, 0)
        )

        table_frame = ttk.Frame(panel, style="Panel.TFrame")
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        self.table = ttk.Treeview(
            table_frame,
            columns=("date", "type", "category", "description", "amount"),
            show="headings",
            selectmode="browse",
        )
        for key, title, width, anchor in (
            ("date", "Date", 100, "w"),
            ("type", "Type", 85, "w"),
            ("category", "Category", 115, "w"),
            ("description", "Description", 220, "w"),
            ("amount", "Amount", 120, "e"),
        ):
            self.table.heading(key, text=title)
            self.table.column(key, width=width, anchor=anchor)
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.table.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.bind("<Double-1>", lambda event: self.edit_selected())

    def _update_categories(self, event=None):
        categories = (
            INCOME_CATEGORIES
            if self.type_var.get() == "Income"
            else EXPENSE_CATEGORIES
        )
        current = self.category_var.get()
        self.category_box.configure(values=categories)
        self.category_var.set(current if current in categories else categories[0])

    def save_transaction(self):
        try:
            amount_cents = parse_amount_to_cents(self.amount_var.get())
            transaction_date = parse_date(self.date_var.get())
        except ValueError as error:
            messagebox.showerror(
                "Check transaction details",
                str(error),
                parent=self.winfo_toplevel(),
            )
            return

        transaction_type = self.type_var.get().lower()
        category = self.category_var.get()
        description = self.description_var.get().strip()
        try:
            if self.editing_id is None:
                self.database.add_transaction(
                    transaction_type,
                    amount_cents,
                    category,
                    transaction_date,
                    description,
                )
            else:
                updated = self.database.update_transaction(
                    self.editing_id,
                    transaction_type,
                    amount_cents,
                    category,
                    transaction_date,
                    description,
                )
                if not updated:
                    raise ValueError("That transaction no longer exists.")
        except ValueError as error:
            messagebox.showerror(
                "Could not save transaction", str(error), parent=self.winfo_toplevel()
            )
            return
        except sqlite3.Error as error:
            messagebox.showerror(
                "Could not save transaction",
                "The transaction could not be saved.\n\n" + str(error),
                parent=self.winfo_toplevel(),
            )
            return

        self.reset_form()
        self.refresh()
        self.on_changed()

    def edit_selected(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo(
                "No transaction selected",
                "Select a transaction to edit.",
                parent=self.winfo_toplevel(),
            )
            return

        try:
            row = self.database.get_transaction(int(selected[0]))
        except (sqlite3.Error, ValueError) as error:
            messagebox.showerror(
                "Could not load transaction",
                str(error),
                parent=self.winfo_toplevel(),
            )
            return
        if row is None:
            messagebox.showinfo(
                "Transaction not found",
                "Refresh the history and try again.",
                parent=self.winfo_toplevel(),
            )
            return

        (
            self.editing_id,
            transaction_type,
            amount_cents,
            category,
            transaction_date,
            description,
        ) = row
        self.type_var.set(transaction_type.title())
        self._update_categories()
        categories = (
            INCOME_CATEGORIES
            if transaction_type == "income"
            else EXPENSE_CATEGORIES
        )
        if category not in categories:
            self.category_box.configure(
                values=categories + (category,)
            )
        self.category_var.set(category)
        whole_amount, fraction = divmod(amount_cents, 100)
        self.amount_var.set("{}.{:02d}".format(whole_amount, fraction))
        self.date_var.set(transaction_date)
        self.description_var.set(description)
        self.save_button.configure(text="Save changes")
        self.cancel_button.pack(fill="x", pady=(8, 0))

    def delete_selected(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo(
                "No transaction selected",
                "Select a transaction to delete.",
                parent=self.winfo_toplevel(),
            )
            return
        if not messagebox.askyesno(
            "Delete transaction",
            "Delete the selected transaction?",
            parent=self.winfo_toplevel(),
        ):
            return
        try:
            self.database.delete_transaction(int(selected[0]))
        except (sqlite3.Error, ValueError) as error:
            messagebox.showerror(
                "Could not delete transaction",
                str(error),
                parent=self.winfo_toplevel(),
            )
            return

        self.reset_form()
        self.refresh()
        self.on_changed()

    def reset_form(self):
        self.editing_id = None
        self.type_var.set("Expense")
        self.amount_var.set("")
        self.category_var.set(EXPENSE_CATEGORIES[0])
        self.date_var.set(date.today().isoformat())
        self.description_var.set("")
        self.category_box.configure(values=EXPENSE_CATEGORIES)
        self.save_button.configure(text="Add transaction")
        self.cancel_button.pack_forget()

    def refresh(self):
        for item in self.table.get_children():
            self.table.delete(item)
        try:
            transactions = self.database.get_transactions()
        except sqlite3.Error as error:
            messagebox.showerror(
                "Could not load transactions",
                str(error),
                parent=self.winfo_toplevel(),
            )
            return

        for transaction_id, transaction_type, amount, category, date_value, description in transactions:
            self.table.insert(
                "",
                "end",
                iid=str(transaction_id),
                values=(
                    date_value,
                    transaction_type.title(),
                    category,
                    description,
                    ("+" if transaction_type == "income" else "-")
                    + format_money(amount),
                ),
            )
