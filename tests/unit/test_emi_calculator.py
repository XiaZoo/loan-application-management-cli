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

class TestEmiEdgeCases:
    """Tests for less common but valid EMI calculation scenarios."""

    def test_calculate_emi_for_small_principal(self):
        """Verify EMI calculation for a relatively small loan amount."""

        result = calculate_emi(
            principal=Decimal("100"),
            annual_interest_rate=Decimal("12"),
            tenure_months=12,
        )

        assert result == Decimal("8.88")

    def test_calculate_emi_for_large_principal(self):
        """Verify EMI calculation for a large loan amount."""

        result = calculate_emi(
            principal=Decimal("10000000"),
            annual_interest_rate=Decimal("8.5"),
            tenure_months=360,
        )

        assert result == Decimal("76891.35")

    def test_calculate_emi_for_high_interest_rate(self):
        """Verify EMI calculation with a relatively high interest rate."""

        result = calculate_emi(
            principal=Decimal("1000000"),
            annual_interest_rate=Decimal("36"),
            tenure_months=120,
        )

        assert result == Decimal("30889.92")

    def test_calculate_emi_for_very_low_interest_rate(self):
        """Verify EMI calculation with a very low positive interest rate."""

        result = calculate_emi(
            principal=Decimal("100000"),
            annual_interest_rate=Decimal("0.01"),
            tenure_months=360,
        )

        assert result == Decimal("278.20")

    def test_calculate_emi_for_one_month_tenure(self):
        """Verify EMI for a loan repaid in a single instalment."""

        result = calculate_emi(
            principal=Decimal("100000"),
            annual_interest_rate=Decimal("12"),
            tenure_months=1,
        )

        assert result == Decimal("101000.00")


class TestFinancialCalculationConsistency:
    """Tests for consistency between EMI and repayment calculations."""

    def test_total_repayment_equals_emi_times_tenure(self):
        """Verify total repayment uses the rounded monthly EMI."""

        principal = Decimal("500000")
        annual_interest_rate = Decimal("12")
        tenure_months = 60

        emi = calculate_emi(
            principal,
            annual_interest_rate,
            tenure_months,
        )

        total_repayment = calculate_total_repayment(
            principal,
            annual_interest_rate,
            tenure_months,
        )

        assert total_repayment == emi * Decimal(tenure_months)

    def test_total_interest_equals_repayment_minus_principal(self):
        """Verify total interest is derived from total repayment."""

        principal = Decimal("500000")
        annual_interest_rate = Decimal("12")
        tenure_months = 60

        total_repayment = calculate_total_repayment(
            principal,
            annual_interest_rate,
            tenure_months,
        )

        total_interest = calculate_total_interest(
            principal,
            annual_interest_rate,
            tenure_months,
        )

        assert total_interest == total_repayment - principal

    def test_total_interest_is_zero_for_zero_interest_loan(self):
        """Verify zero-interest loans do not generate interest."""

        result = calculate_total_interest(
            principal=Decimal("100000"),
            annual_interest_rate=Decimal("0"),
            tenure_months=1,
        )

        assert result == Decimal("0.00")

