from datetime import date
from decimal import Decimal
import pytest

from loan_management.models import RepaymentInstallment


@pytest.fixture
def valid_installment() -> RepaymentInstallment:
    """Provide a valid repayment installment for testing."""

    return RepaymentInstallment(
        installment_number=1,
        due_date=date(2027, 1, 15),
        opening_balance=Decimal("1000.00"),
        installment_amount=Decimal("507.51"),
        interest_component=Decimal("10.00"),
        principal_component=Decimal("497.51"),
        closing_balance=Decimal("502.49"),
    )


def test_create_repayment_installment(valid_installment):
    """Test successful repayment installment creation."""

    assert valid_installment.installment_number == 1
    assert valid_installment.due_date == date(2027, 1, 15)
    assert valid_installment.opening_balance == Decimal("1000.00")
    assert valid_installment.installment_amount == Decimal("507.51")
    assert valid_installment.interest_component == Decimal("10.00")
    assert valid_installment.principal_component == Decimal("497.51")
    assert valid_installment.closing_balance == Decimal("502.49")


def test_installment_number_must_be_positive():
    """Test installment number validation."""

    with pytest.raises(ValueError, match="must be positive"):
        RepaymentInstallment(
            installment_number=0,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("1000.00"),
            installment_amount=Decimal("507.51"),
            interest_component=Decimal("10.00"),
            principal_component=Decimal("497.51"),
            closing_balance=Decimal("502.49"),
        )


def test_installment_amount_must_match_component_sum():
    """Test installment amount consistency."""

    with pytest.raises(ValueError, match="must equal principal"):
        RepaymentInstallment(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("1000.00"),
            installment_amount=Decimal("500.00"),
            interest_component=Decimal("10.00"),
            principal_component=Decimal("497.51"),
            closing_balance=Decimal("502.49"),
        )


def test_closing_balance_must_be_consistent():
    """Test closing balance calculation validation."""

    with pytest.raises(ValueError, match="Closing balance"):
        RepaymentInstallment(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("1000.00"),
            installment_amount=Decimal("507.51"),
            interest_component=Decimal("10.00"),
            principal_component=Decimal("497.51"),
            closing_balance=Decimal("500.00"),
        )


def test_monetary_fields_must_be_decimal():
    """Test monetary field type validation."""

    with pytest.raises(TypeError, match="Decimal"):
        RepaymentInstallment(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=1000.00,
            installment_amount=Decimal("507.51"),
            interest_component=Decimal("10.00"),
            principal_component=Decimal("497.51"),
            closing_balance=Decimal("502.49"),
        )


def test_monetary_fields_cannot_be_negative():
    """Test negative monetary values are rejected."""

    with pytest.raises(ValueError, match="cannot be negative"):
        RepaymentInstallment(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("1000.00"),
            installment_amount=Decimal("507.51"),
            interest_component=Decimal("-10.00"),
            principal_component=Decimal("517.51"),
            closing_balance=Decimal("482.49"),
        )
