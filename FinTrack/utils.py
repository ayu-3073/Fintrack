from datetime import date, datetime
from decimal import Decimal, InvalidOperation


COLORS = {
    "background": "#0b1118",
    "sidebar": "#101923",
    "panel": "#151f2b",
    "panel_light": "#1b2836",
    "border": "#263646",
    "text": "#edf4f5",
    "muted": "#91a2b3",
    "green": "#20c997",
    "green_dark": "#143c36",
    "red": "#f07878",
}

EXPENSE_CATEGORIES = (
    "Food",
    "Transport",
    "Shopping",
    "Bills",
    "Health",
    "Education",
    "Entertainment",
    "Other",
)

INCOME_CATEGORIES = (
    "Salary",
    "Allowance",
    "Scholarship",
    "Gift",
    "Other",
)


def parse_amount_to_cents(value):
    """Validate a positive amount and return an exact integer number of paise."""
    try:
        amount = Decimal(value.strip())
    except (InvalidOperation, AttributeError):
        raise ValueError("Enter a valid amount, such as 125.50.")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    if amount > Decimal("92233720368547758.07"):
        raise ValueError("That amount is too large to save.")

    amount_in_paise = amount * 100
    if amount_in_paise != amount_in_paise.to_integral_value():
        raise ValueError("Use no more than two digits after the decimal point.")
    return int(amount_in_paise)


def parse_date(value):
    """Validate a date in the format used by the form and database."""
    try:
        return datetime.strptime(value.strip(), "%Y-%m-%d").date().isoformat()
    except (ValueError, AttributeError):
        raise ValueError("Enter a valid date in YYYY-MM-DD format.")


def format_money(amount_in_paise):
    amount_in_paise = int(amount_in_paise)
    sign = "-" if amount_in_paise < 0 else ""
    whole, fraction = divmod(abs(amount_in_paise), 100)
    return "{}₹ {:,}.{:02d}".format(sign, whole, fraction)


def current_month():
    return date.today().strftime("%Y-%m")


def month_bounds(month):
    """Return inclusive start and exclusive end dates for a YYYY-MM month."""
    try:
        first_day = datetime.strptime(month + "-01", "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Month must be in YYYY-MM format.")

    if first_day.month == 12:
        next_month = date(first_day.year + 1, 1, 1)
    else:
        next_month = date(first_day.year, first_day.month + 1, 1)
    return first_day.isoformat(), next_month.isoformat()
