from decimal import Decimal

import pytest

from app.fees import calculate_fee


@pytest.mark.parametrize("amount, expected", [
    ("10.00", "2.00"), ("50.00", "2.00"), ("66.67", "2.00"),
    ("100.00", "3.00"), ("1000.00", "30.00"),
])
def test_expected_cases(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


def test_accepts_floats_and_ints():
    assert calculate_fee(100) == Decimal("3.00")
    assert calculate_fee(66.67) == Decimal("2.00")


def test_minimum_fee_boundary():
    assert calculate_fee("66.66") == Decimal("2.00")
    assert calculate_fee("70") == Decimal("2.10")


def test_rounds_half_up_to_cents():
    assert calculate_fee("150.50") == Decimal("4.52")  # 4.515 -> 4.52


@pytest.mark.parametrize("bad", [0, -5, "abc", None, True, float("nan")])
def test_rejects_invalid(bad):
    with pytest.raises(ValueError):
        calculate_fee(bad)
