from decimal import Decimal
import pytest

from loan_management.services import (
    calculate_emi,
    calculate_total_interest,
    calculate_total_repayment,
)


class TestCalculateEmi:
    """Unit tests for monthly EMI calculation."""

    def test_calculate_emi_with_standard_interest_rate(self):
        """Verify EMI calculation for a standard interest-bearing loan."""

        result = calculate_emi(
            principal=Decimal("500000"),
            annual_interest_rate=Decimal("12"),
            tenure_months=60,
        )

        assert result == Decimal("11122.22")

    def test_calculate_emi_with_zero_interest_rate(self):
        """Verify EMI calculation when the interest rate is zero."""

        result = calculate_emi(
            principal=Decimal("120000"),
            annual_interest_rate=Decimal("0"),
            tenure_months=12,
        )

        assert result == Decimal("10000.00")

    def test_calculate_emi_rounds_half_up(self):
        """Verify monetary rounding uses ROUND_HALF_UP."""

        result = calculate_emi(
            principal=Decimal("1"),
            annual_interest_rate=Decimal("0"),
            tenure_months=8,
        )

        assert result == Decimal("0.13")


class TestCalculateTotalRepayment:
    """Unit tests for total repayment calculation."""

    def test_calculate_total_repayment_with_interest(self):
        """Verify total repayment for an interest-bearing loan."""

        result = calculate_total_repayment(
            principal=Decimal("500000"),
            annual_interest_rate=Decimal("12"),
            tenure_months=60,
        )

        assert result == Decimal("667333.20")

    def test_calculate_total_repayment_with_zero_interest(self):
        """Verify total repayment when no interest is charged."""

        result = calculate_total_repayment(
            principal=Decimal("120000"),
            annual_interest_rate=Decimal("0"),
            tenure_months=12,
        )

        assert result == Decimal("120000.00")


class TestCalculateTotalInterest:
    """Unit tests for total interest calculation."""

    def test_calculate_total_interest_with_standard_loan(self):
        """Verify total interest for an interest-bearing loan."""

        result = calculate_total_interest(
            principal=Decimal("500000"),
            annual_interest_rate=Decimal("12"),
            tenure_months=60,
        )

        assert result == Decimal("167333.20")

    def test_calculate_total_interest_with_zero_interest(self):
        """Verify total interest is zero when the interest rate is zero."""

        result = calculate_total_interest(
            principal=Decimal("120000"),
            annual_interest_rate=Decimal("0"),
            tenure_months=12,
        )

        assert result == Decimal("0.00")


class TestEmiInputValidation:
    """Unit tests for EMI input validation."""

    @pytest.mark.parametrize(
        "principal",
        [
            Decimal("0"),
            Decimal("-1000"),
            Decimal("NaN"),
            Decimal("Infinity"),
        ],
    )
    def test_invalid_principal_values_raise_value_error(self, principal):
        with pytest.raises(ValueError):
            calculate_emi(
                principal=principal,
                annual_interest_rate=Decimal("12"),
                tenure_months=12,
            )

    @pytest.mark.parametrize(
        "annual_interest_rate",
        [
            Decimal("-1"),
            Decimal("NaN"),
            Decimal("Infinity"),
        ],
    )
    def test_invalid_interest_rates_raise_value_error(
        self,
        annual_interest_rate,
    ):
        with pytest.raises(ValueError):
            calculate_emi(
                principal=Decimal("100000"),
                annual_interest_rate=annual_interest_rate,
                tenure_months=12,
            )

    @pytest.mark.parametrize("tenure_months", [0, -1])
    def test_invalid_tenure_values_raise_value_error(self, tenure_months):
        with pytest.raises(ValueError):
            calculate_emi(
                principal=Decimal("100000"),
                annual_interest_rate=Decimal("12"),
                tenure_months=tenure_months,
            )

    @pytest.mark.parametrize(
        "principal",
        [
            100000,
            100000.0,
            "100000",
            None,
        ],
    )
    def test_invalid_principal_types_raise_type_error(self, principal):
        with pytest.raises(TypeError):
            calculate_emi(
                principal=principal,
                annual_interest_rate=Decimal("12"),
                tenure_months=12,
            )

    @pytest.mark.parametrize(
        "annual_interest_rate",
        [
            12,
            12.0,
            "12",
            None,
        ],
    )
    def test_invalid_interest_rate_types_raise_type_error(
        self,
        annual_interest_rate,
    ):
        with pytest.raises(TypeError):
            calculate_emi(
                principal=Decimal("100000"),
                annual_interest_rate=annual_interest_rate,
                tenure_months=12,
            )

    @pytest.mark.parametrize("tenure_months", [12.0, "12", True, None])
    def test_invalid_tenure_types_raise_type_error(self, tenure_months):
        with pytest.raises(TypeError):
            calculate_emi(
                principal=Decimal("100000"),
                annual_interest_rate=Decimal("12"),
                tenure_months=tenure_months,
            )
