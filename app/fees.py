"""Transfer fee calculation: 3% of the amount, with a minimum fee of 2.00 USD."""
from decimal import Decimal, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")
CENT = Decimal("0.01")


def calculate_fee(amount) -> Decimal:
    """Return the fee in USD, rounded half-up to cents.

    Fixes vs. the original function:
      * rate was 0.3 (30%) instead of 0.03 (3%)
      * `fee == 2` was a comparison, not an assignment, so the minimum never applied
      * round(fee) rounded to whole dollars, losing cents
      * floats are inexact for money, so Decimal is used
    """
    if isinstance(amount, bool):
        raise ValueError("amount must be a number")
    try:
        value = Decimal(str(amount))
    except Exception:
        raise ValueError("amount must be a number")
    if not value.is_finite() or value <= 0:
        raise ValueError("amount must be greater than 0")
    fee = max((value * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP), MIN_FEE)
    return fee
