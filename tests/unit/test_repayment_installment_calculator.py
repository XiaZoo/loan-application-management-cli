from datetime import date
from decimal import Decimal
import pytest

from loan_management.models import RepaymentInstallment
from loan_management.services.repayment_installment_calculator import RepaymentInstallmentCalculator


@pytest.fixture
def calculator():
    """Provide the installment calculator."""

    return RepaymentInstallmentCalculator()


def test_calculate_regular_installment(calculator):
    """Test regular installment calculation."""

    installment = calculator.calculate_installment(
        installment_number=1,
        due_date=date(2027, 1, 15),
        opening_balance=Decimal("100000.00"),
        regular_emi=Decimal("8884.88"),
        annual_interest_rate=Decimal("12.00"),
    )

    assert isinstance(installment, RepaymentInstallment)
    assert installment.interest_component == Decimal("1000.00")
    assert installment.principal_component == Decimal("7884.88")
    assert installment.installment_amount == Decimal("8884.88")
    assert installment.closing_balance == Decimal("92115.12")


def test_calculate_final_installment(calculator):
    """Test final installment adjustment."""

    installment = calculator.calculate_installment(
        installment_number=12,
        due_date=date(2027, 12, 15),
        opening_balance=Decimal("8000.00"),
        regular_emi=Decimal("8884.88"),
        annual_interest_rate=Decimal("12.00"),
        is_final_installment=True,
    )

    assert installment.interest_component == Decimal("80.00")
    assert installment.principal_component == Decimal("8000.00")
    assert installment.installment_amount == Decimal("8080.00")
    assert installment.closing_balance == Decimal("0.00")


def test_calculate_zero_interest_installment(calculator):
    """Test installment calculation when interest rate is zero."""

    installment = calculator.calculate_installment(
        installment_number=1,
        due_date=date(2027, 1, 15),
        opening_balance=Decimal("1000.00"),
        regular_emi=Decimal("250.00"),
        annual_interest_rate=Decimal("0.00"),
    )

    assert installment.interest_component == Decimal("0.00")
    assert installment.principal_component == Decimal("250.00")
    assert installment.installment_amount == Decimal("250.00")
    assert installment.closing_balance == Decimal("750.00")


def test_interest_rounding_uses_round_half_up(calculator):
    """Test half-up rounding for installment interest."""

    installment = calculator.calculate_installment(
        installment_number=1,
        due_date=date(2027, 1, 15),
        opening_balance=Decimal("1000.00"),
        regular_emi=Decimal("100.00"),
        annual_interest_rate=Decimal("12.006"),
    )

    assert installment.interest_component == Decimal("10.01")
    assert installment.principal_component == Decimal("89.99")
    assert installment.closing_balance == Decimal("910.01")


def test_regular_emi_must_exceed_interest(calculator):
    """Test invalid EMI where interest exceeds the installment amount."""

    with pytest.raises(ValueError, match="Principal component"):
        calculator.calculate_installment(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("10000.00"),
            regular_emi=Decimal("50.00"),
            annual_interest_rate=Decimal("12.00"),
        )


def test_regular_installment_cannot_close_loan(calculator):
    """Test that full principal repayment requires final installment flag."""

    with pytest.raises(ValueError, match="fully repay"):
        calculator.calculate_installment(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("100.00"),
            regular_emi=Decimal("101.00"),
            annual_interest_rate=Decimal("12.00"),
        )


def test_final_installment_closes_outstanding_balance(calculator):
    """Test that final installment fully clears outstanding principal."""

    installment = calculator.calculate_installment(
        installment_number=2,
        due_date=date(2027, 2, 15),
        opening_balance=Decimal("500.00"),
        regular_emi=Decimal("507.51"),
        annual_interest_rate=Decimal("12.00"),
        is_final_installment=True,
    )

    assert installment.closing_balance == Decimal("0.00")
    assert installment.principal_component == Decimal("500.00")
    assert installment.installment_amount == Decimal("505.00")
