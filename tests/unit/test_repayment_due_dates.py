from datetime import date, datetime
import pytest

from loan_management.utils import generate_monthly_due_dates

def test_generate_monthly_due_dates_for_regular_months():
    result = generate_monthly_due_dates(
        date(2027, 1, 15),
        4,
    )

    assert result == (
        date(2027, 1, 15),
        date(2027, 2, 15),
        date(2027, 3, 15),
        date(2027, 4, 15),
    )


def test_generate_monthly_due_dates_preserves_month_end_anchor():
    result = generate_monthly_due_dates(
        date(2027, 1, 31),
        5,
    )

    assert result == (
        date(2027, 1, 31),
        date(2027, 2, 28),
        date(2027, 3, 31),
        date(2027, 4, 30),
        date(2027, 5, 31),
    )


def test_generate_monthly_due_dates_handles_leap_year():
    result = generate_monthly_due_dates(
        date(2028, 1, 31),
        3,
    )

    assert result == (
        date(2028, 1, 31),
        date(2028, 2, 29),
        date(2028, 3, 31),
    )


def test_generate_monthly_due_dates_handles_year_transition():
    result = generate_monthly_due_dates(
        date(2027, 11, 30),
        4,
    )

    assert result == (
        date(2027, 11, 30),
        date(2027, 12, 30),
        date(2028, 1, 30),
        date(2028, 2, 29),
    )


def test_generate_monthly_due_dates_returns_tuple():
    result = generate_monthly_due_dates(
        date(2027, 1, 15),
        3,
    )

    assert isinstance(result, tuple)


def test_generate_monthly_due_dates_rejects_invalid_date():
    with pytest.raises(TypeError):
        generate_monthly_due_dates("2027-01-15", 3)


def test_generate_monthly_due_dates_rejects_datetime():
    with pytest.raises(TypeError):
        generate_monthly_due_dates(
            datetime(2027, 1, 15),
            3,
        )


def test_generate_monthly_due_dates_rejects_non_integer_count():
    with pytest.raises(TypeError):
        generate_monthly_due_dates(date(2027, 1, 15), 3.5)


def test_generate_monthly_due_dates_rejects_boolean_count():
    with pytest.raises(TypeError):
        generate_monthly_due_dates(date(2027, 1, 15), True)


def test_generate_monthly_due_dates_rejects_zero_installments():
    with pytest.raises(ValueError):
        generate_monthly_due_dates(date(2027, 1, 15), 0)


def test_generate_monthly_due_dates_rejects_negative_installments():
    with pytest.raises(ValueError):
        generate_monthly_due_dates(date(2027, 1, 15), -1)
