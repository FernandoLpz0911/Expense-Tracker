"""Money is kept in whole cents, never a float, so totals add up exactly."""
from decimal import Decimal, InvalidOperation


class BadAmount(ValueError):
    """Raised when an amount is not a positive number of dollars."""


def parse_cents(text: str) -> int:
    """
    Turn a typed amount such as "12.50" into 1250 cents.

    Refuses anything that is not a real, positive amount: a negative number,
    zero, "nan", blanks, and words. These were the inputs that corrupted the
    first version, where float("nan") sailed through and poisoned the total.
    """
    cleaned = str(text).strip().lstrip("$")
    try:
        dollars = Decimal(cleaned)
    except (InvalidOperation, ValueError):
        raise BadAmount(f"{text!r} is not an amount")
    if not dollars.is_finite():
        raise BadAmount(f"{text!r} is not a finite amount")
    cents = (dollars * 100).to_integral_value(rounding="ROUND_HALF_UP")
    if cents <= 0:
        raise BadAmount("an amount has to be more than zero")
    return int(cents)


def format_cents(cents: int) -> str:
    """Show 1250 cents as "$12.50"."""
    return f"${cents / 100:.2f}"
