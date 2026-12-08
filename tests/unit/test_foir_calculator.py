from decimal import Decimal
import pytest

from loan_management.utils import calculate_foir_percentage


@pytest.mark.parametrize(
    "income, existing_obligations, proposed_emi, expected",
    [
        (
            Decimal("50000"),
            Decimal("5000"),
            Decimal("10000"),
            Decimal("30.00"),
        ),
        (
            Decimal("50000"),
            Decimal("10000"),
            Decimal("15000"),
            Decimal("50.00"),
        ),
        (
            Decimal("40000"),
            Decimal("10000"),
            Decimal("12000"),
            Decimal("55.00"),
        ),
        (
            Decimal("50000"),
            Decimal("0"),
            Decimal("10000"),
            Decimal("20.00"),
        ),
        (
            Decimal("300"),
            Decimal("1"),
            Decimal("1"),
            Decimal("0.67"),
        ),
    ],
)
def test_calculate_foir_percentage(
    income,
    existing_obligations,
    proposed_emi,
    expected,
):
    """Verify FOIR calculation for valid financial inputs."""

    result = calculate_foir_percentage(
        income,
        existing_obligations,
        proposed_emi,
    )

    assert result == expected


@pytest.mark.parametrize(
    "income, existing_obligations, proposed_emi",
    [
        (
            Decimal("0"),
            Decimal("5000"),
            Decimal("10000"),
        ),
        (
            Decimal("-50000"),
            Decimal("5000"),
            Decimal("10000"),
        ),
        (
            Decimal("50000"),
            Decimal("-5000"),
            Decimal("10000"),
        ),
        (
            Decimal("50000"),
            Decimal("5000"),
            Decimal("-10000"),
        ),
    ],
)
def test_calculate_foir_percentage_with_invalid_values(
    income,
    existing_obligations,
    proposed_emi,
):
    """Verify invalid financial values raise ValueError."""

    with pytest.raises(ValueError):
        calculate_foir_percentage(
            income,
            existing_obligations,
            proposed_emi,
        )


def test_calculate_foir_percentage_with_zero_income():
    """Verify zero monthly income is not accepted."""

    with pytest.raises(ValueError):
        calculate_foir_percentage(
            Decimal("0"),
            Decimal("5000"),
            Decimal("10000"),
        )


def test_calculate_foir_percentage_with_float_input():
    """Verify float inputs are rejected."""

    with pytest.raises(TypeError):
        calculate_foir_percentage(
            50000.0,
            Decimal("5000"),
            Decimal("10000"),
        )


@pytest.mark.parametrize(
    "invalid_value",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_calculate_foir_percentage_with_non_finite_values(
    invalid_value,
):
    """Verify non-finite financial inputs are rejected."""

    with pytest.raises(ValueError):
        calculate_foir_percentage(
            invalid_value,
            Decimal("5000"),
            Decimal("10000"),
        )
