from datetime import datetime
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

from utils import COLORS, current_month


CHART_COLORS = (
    "#20c997",
    "#18a879",
    "#46d6a5",
    "#57b7a2",
    "#68a9b7",
    "#8f9eae",
    "#3d8f79",
    "#b4c5cf",
)


class CategoryChart(ttk.Frame):
    """Reusable Matplotlib chart for spending grouped by category."""

    def __init__(self, parent, database, **kwargs):
        super().__init__(parent, style="Panel.TFrame", **kwargs)
        self.database = database
        self.figure = Figure(figsize=(6.4, 3.6), dpi=100, facecolor=COLORS["panel"])
        self.axis = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.refresh(current_month())

    def refresh(self, month=None):
        if month is None:
            month = current_month()
        category_totals = self.database.get_category_totals(month)
        self.axis.clear()
        self.axis.set_facecolor(COLORS["panel"])

        if category_totals:
            categories = [item[0] for item in category_totals]
            amounts = [item[1] / 100 for item in category_totals]
            colors = [
                CHART_COLORS[index % len(CHART_COLORS)]
                for index in range(len(categories))
            ]
            self.axis.barh(categories, amounts, color=colors, height=0.58)
            self.axis.invert_yaxis()
            self.axis.xaxis.set_major_formatter(
                FuncFormatter(lambda value, position: "₹{:,.0f}".format(value))
            )
            self.axis.grid(axis="x", color=COLORS["border"], linewidth=0.7)
            self.axis.set_axisbelow(True)
            self.axis.tick_params(axis="x", colors=COLORS["muted"], labelsize=8)
            self.axis.tick_params(axis="y", colors=COLORS["text"], labelsize=9)
            self.axis.spines["bottom"].set_color(COLORS["border"])
        else:
            self.axis.text(
                0.5,
                0.5,
                "No expense data for this month yet",
                color=COLORS["muted"],
                ha="center",
                va="center",
                transform=self.axis.transAxes,
                fontsize=10,
            )
            self.axis.set_xticks([])
            self.axis.set_yticks([])

        for name in ("top", "right", "left"):
            self.axis.spines[name].set_visible(False)
        self.figure.tight_layout(pad=1.8)
        self.canvas.draw_idle()


class AnalyticsPage(ttk.Frame):
    def __init__(self, parent, database):
        super().__init__(parent, style="App.TFrame", padding=22)
        self.database = database

        heading = ttk.Frame(self, style="App.TFrame")
        heading.pack(fill="x", pady=(0, 14))
        ttk.Label(
            heading, text="Category spending", style="SectionTitle.TLabel"
        ).pack(anchor="w")
        self.month_label = ttk.Label(heading, style="Muted.TLabel")
        self.month_label.pack(anchor="w", pady=(4, 0))

        panel = ttk.Frame(self, style="Panel.TFrame", padding=14)
        panel.pack(fill="both", expand=True)
        self.chart = CategoryChart(panel, database)
        self.chart.pack(fill="both", expand=True)

    def refresh(self):
        month = current_month()
        self.month_label.configure(
            text="Expense totals for {}".format(
                datetime.strptime(month, "%Y-%m").strftime("%B %Y")
            )
        )
        self.chart.refresh(month)
