from datetime import date, timedelta
from decimal import Decimal
import pytest

from loan_management.models import (Customer, Loan, EligibilityAssessmentRequest)
from loan_management.validators import EligibilityValidator
from loan_management.exceptions import (InvalidEligibilityRequestError, EligibilityValidationError)


@pytest.fixture
def customer():
    """Provide a valid customer for eligibility tests."""

    return Customer(
        customer_id="CUST-123",
        full_name="John Doe",
        email="john@example.com",
        phone_number="9876543210",
        date_of_birth=date(1995, 5, 15),
        address="Bhubaneswar",
    )


@pytest.fixture
def loan():
    """Provide a valid loan application for eligibility tests."""

    return Loan(
        loan_application_id="LOAN-123",
        customer_id="CUST-123",
        loan_amount=Decimal("500000"),
        tenure_months=60,
        interest_rate=Decimal("12.5"),
    )


@pytest.fixture
def assessment_request(customer, loan):
    """Provide a valid eligibility assessment request."""

    return EligibilityAssessmentRequest(
        customer=customer,
        loan=loan,
        monthly_income=Decimal("50000"),
        existing_monthly_obligations=Decimal("5000"),
        proposed_emi=Decimal("10000"),
    )


def test_validate_eligibility_request_success(assessment_request):
    """Verify a valid assessment request passes validation."""

    result = EligibilityValidator.validate(assessment_request)

    assert result is None


def test_validate_with_invalid_request_type():
    """Verify an incorrect request type raises TypeError."""

    with pytest.raises(InvalidEligibilityRequestError):
        EligibilityValidator.validate("invalid request")


def test_validate_with_mismatched_customer_and_loan(
    customer,
    loan,
    assessment_request,
):
    """Verify customer and loan IDs must match."""

    loan.customer_id = "CUST-456"

    with pytest.raises(EligibilityValidationError, match="Customer ID must match"):
        EligibilityValidator.validate(assessment_request)


def test_validate_with_future_date_of_birth(
    customer,
    assessment_request,
):
    """Verify future date of birth is rejected."""

    customer.date_of_birth = date.today() + timedelta(days=1)

    with pytest.raises(EligibilityValidationError, match="future"):
        EligibilityValidator.validate(assessment_request)


@pytest.mark.parametrize(
    "field_name, invalid_value",
    [
        ("monthly_income", Decimal("0")),
        ("monthly_income", Decimal("-1000")),
        ("existing_monthly_obligations", Decimal("-1000")),
        ("proposed_emi", Decimal("0")),
        ("proposed_emi", Decimal("-1000")),
    ],
)
def test_validate_with_invalid_financial_values(
    assessment_request,
    field_name,
    invalid_value,
):
    """Verify invalid financial values are rejected."""

    object.__setattr__(
        assessment_request,
        field_name,
        invalid_value,
    )

    with pytest.raises(EligibilityValidationError):
        EligibilityValidator.validate(assessment_request)


@pytest.mark.parametrize(
    "field_name",
    [
        "monthly_income",
        "existing_monthly_obligations",
        "proposed_emi",
    ],
)
def test_validate_with_incorrect_financial_types(
    assessment_request,
    field_name,
):
    """Verify financial inputs must use Decimal."""

    object.__setattr__(
        assessment_request,
        field_name,
        50000.0,
    )

    with pytest.raises(InvalidEligibilityRequestError):
        EligibilityValidator.validate(assessment_request)


@pytest.mark.parametrize(
    "invalid_value",
    [
        Decimal("NaN"),
        Decimal("Infinity"),
        Decimal("-Infinity"),
    ],
)
def test_validate_with_non_finite_financial_values(
    assessment_request,
    invalid_value,
):
    """Verify non-finite financial values are rejected."""

    object.__setattr__(
        assessment_request,
        "monthly_income",
        invalid_value,
    )

    with pytest.raises(EligibilityValidationError):
        EligibilityValidator.validate(assessment_request)
