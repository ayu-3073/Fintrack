import sqlite3
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk

from analytics import AnalyticsPage
from budget import BudgetPage
from dashboard import DashboardPage
from database import FinanceDatabase
from transactions import TransactionsPage
from utils import COLORS


APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
DATABASE_PATH = DATA_DIR / "expenses.db"
LEGACY_DATABASE_PATH = APP_DIR.parent / "expenses.db"


class FinTrackApp:
    def __init__(self, root, database):
        self.root = root
        self.database = database
        self.current_page = "Dashboard"

        self.root.title("FinTrack")
        self.root.geometry("1240x780")
        self.root.minsize(1000, 680)
        self.root.configure(background=COLORS["background"])
        self._configure_styles()
        self._build_layout()
        self.show_page("Dashboard")

    def _configure_styles(self):
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("App.TFrame", background=COLORS["background"])
        style.configure("Sidebar.TFrame", background=COLORS["sidebar"])
        style.configure("Panel.TFrame", background=COLORS["panel"])
        style.configure(
            "Brand.TLabel",
            background=COLORS["sidebar"],
            foreground=COLORS["text"],
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "BrandAccent.TLabel",
            background=COLORS["sidebar"],
            foreground=COLORS["green"],
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "PageTitle.TLabel",
            background=COLORS["background"],
            foreground=COLORS["text"],
            font=("Segoe UI", 21, "bold"),
        )
        style.configure(
            "SectionTitle.TLabel",
            background=COLORS["panel"],
            foreground=COLORS["text"],
            font=("Segoe UI", 12, "bold"),
        )
        style.configure(
            "Body.TLabel",
            background=COLORS["panel"],
            foreground=COLORS["text"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "Muted.TLabel",
            background=COLORS["panel"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 9),
        )
        style.configure(
            "Nav.TButton",
            background=COLORS["sidebar"],
            foreground=COLORS["muted"],
            anchor="w",
            padding=(14, 12),
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.map(
            "Nav.TButton",
            background=[("active", COLORS["panel_light"])],
            foreground=[("active", COLORS["text"])],
        )
        style.configure(
            "ActiveNav.TButton",
            background=COLORS["green_dark"],
            foreground=COLORS["green"],
            anchor="w",
            padding=(14, 12),
            font=("Segoe UI", 10, "bold"),
            borderwidth=0,
        )
        style.map(
            "ActiveNav.TButton",
            background=[("active", COLORS["green_dark"])],
            foreground=[("active", COLORS["green"])],
        )
        style.configure(
            "TButton",
            background=COLORS["panel_light"],
            foreground=COLORS["text"],
            padding=(10, 8),
            font=("Segoe UI", 9),
            borderwidth=0,
        )
        style.map(
            "TButton",
            background=[("active", COLORS["border"]), ("pressed", COLORS["border"])],
        )
        style.configure(
            "Accent.TButton",
            background=COLORS["green"],
            foreground="#07130f",
            padding=(12, 9),
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#43d9aa"), ("pressed", "#18a879")],
        )
        style.configure(
            "Danger.TButton",
            background="#3a242b",
            foreground="#f3a0a0",
            padding=(10, 8),
            font=("Segoe UI", 9),
        )
        style.map("Danger.TButton", background=[("active", "#503039")])
        style.configure(
            "TEntry",
            fieldbackground=COLORS["panel_light"],
            foreground=COLORS["text"],
            insertcolor=COLORS["text"],
            padding=8,
            bordercolor=COLORS["border"],
        )
        style.configure(
            "TCombobox",
            fieldbackground=COLORS["panel_light"],
            foreground=COLORS["text"],
            padding=7,
            arrowcolor=COLORS["muted"],
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", COLORS["panel_light"])],
            foreground=[("readonly", COLORS["text"])],
        )
        style.configure(
            "Treeview",
            background=COLORS["panel"],
            fieldbackground=COLORS["panel"],
            foreground=COLORS["text"],
            rowheight=34,
            font=("Segoe UI", 9),
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background=COLORS["panel_light"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            padding=9,
            borderwidth=0,
        )
        style.map(
            "Treeview",
            background=[("selected", COLORS["green_dark"])],
            foreground=[("selected", COLORS["text"])],
        )
        style.configure(
            "Budget.Horizontal.TProgressbar",
            troughcolor=COLORS["panel_light"],
            background=COLORS["green"],
            bordercolor=COLORS["panel_light"],
            lightcolor=COLORS["green"],
            darkcolor=COLORS["green"],
        )

    def _build_layout(self):
        shell = ttk.Frame(self.root, style="App.TFrame")
        shell.pack(fill="both", expand=True)
        shell.columnconfigure(1, weight=1)
        shell.rowconfigure(0, weight=1)

        sidebar = ttk.Frame(shell, style="Sidebar.TFrame", width=218, padding=(16, 22))
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        brand = ttk.Frame(sidebar, style="Sidebar.TFrame")
        brand.pack(anchor="w", padx=8, pady=(1, 36))
        ttk.Label(brand, text="Fin", style="Brand.TLabel").pack(side="left")
        ttk.Label(brand, text="Track", style="BrandAccent.TLabel").pack(side="left")

        self.nav_buttons = {}
        for name, symbol in (
            ("Dashboard", "▦"),
            ("Transactions", "⇄"),
            ("Budget", "◉"),
            ("Analytics", "▥"),
        ):
            button = ttk.Button(
                sidebar,
                text="{}   {}".format(symbol, name),
                style="Nav.TButton",
                command=lambda page=name: self.show_page(page),
            )
            button.pack(fill="x", pady=3)
            self.nav_buttons[name] = button

        ttk.Label(
            sidebar,
            text="LOCAL SQLITE  •  PRIVATE",
            background=COLORS["sidebar"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 8),
        ).pack(side="bottom", anchor="w", padx=8, pady=(0, 5))

        main_area = ttk.Frame(shell, style="App.TFrame")
        main_area.grid(row=0, column=1, sticky="nsew")
        main_area.columnconfigure(0, weight=1)
        main_area.rowconfigure(1, weight=1)

        header = ttk.Frame(main_area, style="App.TFrame", padding=(24, 20, 24, 12))
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        self.page_title = ttk.Label(header, style="PageTitle.TLabel")
        self.page_title.grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text=datetime.now().strftime("%B %Y"),
            background=COLORS["background"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 10),
        ).grid(row=0, column=1, sticky="e")

        self.page_container = ttk.Frame(main_area, style="App.TFrame")
        self.page_container.grid(row=1, column=0, sticky="nsew")
        self.page_container.rowconfigure(0, weight=1)
        self.page_container.columnconfigure(0, weight=1)

        self.pages = {
            "Dashboard": DashboardPage(self.page_container, self.database),
            "Transactions": TransactionsPage(
                self.page_container, self.database, self.refresh_pages
            ),
            "Budget": BudgetPage(
                self.page_container, self.database, self.refresh_pages
            ),
            "Analytics": AnalyticsPage(self.page_container, self.database),
        }
        for page in self.pages.values():
            page.grid(row=0, column=0, sticky="nsew")

    def show_page(self, name):
        self.current_page = name
        self.page_title.configure(text=name)
        for page_name, button in self.nav_buttons.items():
            button.configure(
                style="ActiveNav.TButton" if page_name == name else "Nav.TButton"
            )
        page = self.pages[name]
        page.tkraise()
        refresh = getattr(page, "refresh", None)
        if refresh:
            refresh()

    def refresh_pages(self):
        for page in self.pages.values():
            refresh = getattr(page, "refresh", None)
            if refresh:
                refresh()


def main():
    root = tk.Tk()
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        database = FinanceDatabase(DATABASE_PATH, LEGACY_DATABASE_PATH)
        database.initialize()
        FinTrackApp(root, database)
    except (sqlite3.Error, OSError) as error:
        messagebox.showerror(
            "FinTrack could not start",
            "The database could not be opened.\n\n" + str(error),
            parent=root,
        )
        root.destroy()
        return

    root.mainloop()


if __name__ == "__main__":
    main()
