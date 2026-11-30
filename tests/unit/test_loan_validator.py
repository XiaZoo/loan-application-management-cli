import pytest
from decimal import Decimal

from loan_management.exceptions import LoanValidationError
from loan_management.models import Loan
from loan_management.validators import LoanValidator



@pytest.fixture
def valid_loan() -> Loan:

    return Loan(
        loan_application_id = "LOAN-123",
        customer_id =  "CUST-123",
        loan_amount =  Decimal("50000.00"),
        tenure_months =  36,
        interest_rate =  Decimal("12.50")
    )


def test_validate_valid_loan(valid_loan):
    """Verify that a valid loan application passes validation."""

    result = LoanValidator.validate(valid_loan)

    assert result is None


def test_validate_zero_interest_rate(valid_loan):
    """Verify that a zero-interest loan passes validation."""

    valid_loan.interest_rate = Decimal("0")

    result = LoanValidator.validate(valid_loan)

    assert result is None


@pytest.mark.parametrize(
    "loan_amount",
    [
        Decimal("0"),
        Decimal("-1000"),
        Decimal("NaN"),
        Decimal("Infinity"),
        500000.00,
    ],
)
def test_validate_invalid_loan_amount(loan_amount, valid_loan):
    """Verify that invalid loan amounts raise LoanValidationError."""

    valid_loan.loan_amount = loan_amount

    with pytest.raises(LoanValidationError):
        LoanValidator.validate(valid_loan)


@pytest.mark.parametrize(
    "tenure_months",
    [
        0,
        -12,
        12.5,
        True,
        "36",
    ],
)
def test_validate_invalid_loan_tenure(tenure_months, valid_loan):
    """Verify that invalid loan tenures raise LoanValidationError."""

    valid_loan.tenure_months = tenure_months

    with pytest.raises(LoanValidationError):
        LoanValidator.validate(valid_loan)


@pytest.mark.parametrize(
    "interest_rate",
    [
        Decimal("-1"),
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
        12.5,
    ],
)
def test_validate_invalid_interest_rate(interest_rate, valid_loan):
    """Verify that invalid interest rates raise LoanValidationError."""

    valid_loan.interest_rate = interest_rate

    with pytest.raises(LoanValidationError):
        LoanValidator.validate(valid_loan)


def test_validate_multiple_invalid_attributes(valid_loan):
    """Verify that all validation errors are collected together."""


    valid_loan.loan_amount = Decimal("-1000")
    valid_loan.tenure_months = 0
    valid_loan.interest_rate = Decimal("-5")

    with pytest.raises(LoanValidationError) as exc_info:
        LoanValidator.validate(valid_loan)

    error_message = str(exc_info.value)

    assert "Loan amount must be greater than zero." in error_message
    assert "Loan tenure must be greater than zero." in error_message
    assert "Interest rate cannot be negative." in error_message
 