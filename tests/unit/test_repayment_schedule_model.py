from datetime import date
from decimal import Decimal
import pytest


from loan_management.models import (RepaymentInstallment, RepaymentSchedule)


@pytest.fixture
def valid_repayment_schedule() -> RepaymentSchedule:
    """Provide a valid repayment schedule for testing."""

    installments = (
        RepaymentInstallment(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("1000.00"),
            installment_amount=Decimal("507.51"),
            interest_component=Decimal("10.00"),
            principal_component=Decimal("497.51"),
            closing_balance=Decimal("502.49"),
        ),
        RepaymentInstallment(
            installment_number=2,
            due_date=date(2027, 2, 15),
            opening_balance=Decimal("502.49"),
            installment_amount=Decimal("507.51"),
            interest_component=Decimal("5.02"),
            principal_component=Decimal("502.49"),
            closing_balance=Decimal("0.00"),
        ),
    )

    return RepaymentSchedule(
        loan_application_id="LOAN-123",
        loan_amount=Decimal("1000.00"),
        interest_rate=Decimal("12.00"),
        tenure_months=2,
        regular_emi=Decimal("507.51"),
        installments=installments,
    )


def test_create_repayment_schedule(valid_repayment_schedule):
    """Test successful repayment schedule creation."""

    assert valid_repayment_schedule.loan_application_id == "LOAN-123"
    assert valid_repayment_schedule.loan_amount == Decimal("1000.00")
    assert valid_repayment_schedule.interest_rate == Decimal("12.00")
    assert valid_repayment_schedule.tenure_months == 2
    assert valid_repayment_schedule.regular_emi == Decimal("507.51")


def test_total_principal_repaid(valid_repayment_schedule):
    """Test total principal calculation."""

    assert (
        valid_repayment_schedule.total_principal_repaid
        == Decimal("1000.00")
    )


def test_total_interest_payable(valid_repayment_schedule):
    """Test total interest calculation."""

    assert (
        valid_repayment_schedule.total_interest_payable
        == Decimal("15.02")
    )


def test_total_repayment_amount(valid_repayment_schedule):
    """Test total repayment calculation."""

    assert (
        valid_repayment_schedule.total_repayment_amount
        == Decimal("1015.02")
    )


def test_total_installments(valid_repayment_schedule):
    """Test total installment count."""

    assert valid_repayment_schedule.total_installments == 2


def test_installment_count_must_match_tenure():
    """Test installment count validation."""

    with pytest.raises(ValueError, match="must match loan tenure"):
        RepaymentSchedule(
            loan_application_id="LOAN-123",
            loan_amount=Decimal("1000.00"),
            interest_rate=Decimal("12.00"),
            tenure_months=3,
            regular_emi=Decimal("507.51"),
            installments=(),
        )


def test_installment_numbers_must_be_sequential():
    """Test installment numbering validation."""

    first = RepaymentInstallment(
        installment_number=2,
        due_date=date(2027, 1, 15),
        opening_balance=Decimal("1000.00"),
        installment_amount=Decimal("507.51"),
        interest_component=Decimal("10.00"),
        principal_component=Decimal("497.51"),
        closing_balance=Decimal("502.49"),
    )

    second = RepaymentInstallment(
        installment_number=3,
        due_date=date(2027, 2, 15),
        opening_balance=Decimal("502.49"),
        installment_amount=Decimal("507.51"),
        interest_component=Decimal("5.02"),
        principal_component=Decimal("502.49"),
        closing_balance=Decimal("0.00"),
    )

    with pytest.raises(ValueError, match="must be sequential"):
        RepaymentSchedule(
            loan_application_id="LOAN-123",
            loan_amount=Decimal("1000.00"),
            interest_rate=Decimal("12.00"),
            tenure_months=2,
            regular_emi=Decimal("507.51"),
            installments=(first, second),
        )


def test_final_closing_balance_must_be_zero():
    """Test final outstanding balance validation."""

    first = RepaymentInstallment(
        installment_number=1,
        due_date=date(2027, 1, 15),
        opening_balance=Decimal("1000.00"),
        installment_amount=Decimal("507.51"),
        interest_component=Decimal("10.00"),
        principal_component=Decimal("497.51"),
        closing_balance=Decimal("502.49"),
    )

    second = RepaymentInstallment(
        installment_number=2,
        due_date=date(2027, 2, 15),
        opening_balance=Decimal("502.49"),
        installment_amount=Decimal("500.00"),
        interest_component=Decimal("5.02"),
        principal_component=Decimal("494.98"),
        closing_balance=Decimal("7.51"),
    )

    with pytest.raises(ValueError, match="must equal the original loan"):
        RepaymentSchedule(
            loan_application_id="LOAN-123",
            loan_amount=Decimal("1000.00"),
            interest_rate=Decimal("12.00"),
            tenure_months=2,
            regular_emi=Decimal("507.51"),
            installments=(first, second),
        )
