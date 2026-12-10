from datetime import date, datetime
from decimal import Decimal
import pytest

from loan_management.models import EligibilityAssessmentRequest
from loan_management.services import EligibilityAssessmentService
from loan_management.models import (Customer, Loan)
from loan_management.enums import LoanStatus


@pytest.fixture
def service():
    return EligibilityAssessmentService()

@pytest.fixture
def customer():
    return Customer(
            customer_id="CUST-123456789ABC",
            full_name="John Doe",
            email="john@example.com",
            phone_number="9876543210",
            date_of_birth=date(1998, 5, 15),
            address="Bhubaneswar, Odisha",
        )

@pytest.fixture
def loan():
    return Loan(
            loan_application_id="LOAN-123",
            customer_id="CUST-123",
            loan_amount=Decimal("500000.50"),
            tenure_months=36,
            interest_rate=Decimal("12.50"),
            status=LoanStatus.PENDING,
        )

@pytest.fixture
def assessment_request(customer, loan):
    return EligibilityAssessmentRequest(
        customer=customer,
        loan=loan,
        monthly_income=Decimal("40000.00"),
        existing_monthly_obligations=Decimal("10000.00"),
        proposed_emi=Decimal("12000.00"),
    )


def test_age_rule_passes_when_customer_meets_minimum_age(
    service, assessment_request
):
    result = service._evaluate_age_rule(
        assessment_request,
        as_of_date=date(2026, 12, 8),
    )

    assert result.passed is True
    assert result.reason is None


def test_age_rule_fails_when_customer_is_below_minimum_age(
    service, assessment_request
):
    assessment_request.customer.date_of_birth = date(2016, 8, 15)
    result = service._evaluate_age_rule(
        assessment_request,
        as_of_date=date(2026, 12, 8),
    )

    # Adapt the fixture DOB to a customer below 21
    # if your existing customer fixture is older.
    assert result.passed is False
    assert result.reason is not None


def test_income_rule_passes_when_income_meets_minimum(
    service, assessment_request
):
    result = service._evaluate_income_rule(assessment_request)

    assert result.passed is True
    assert result.reason is None


def test_income_rule_fails_when_income_is_below_minimum(
    service, assessment_request
):
    object.__setattr__(
        assessment_request,
        "monthly_income",
        Decimal("20000.00"),
    )

    result = service._evaluate_income_rule(assessment_request)

    assert result.passed is False
    assert result.reason is not None


@pytest.mark.parametrize(
    ("foir", "expected"),
    [
        (Decimal("40.00"), True),
        (Decimal("50.00"), True),
        (Decimal("55.00"), False),
    ],
)
def test_foir_rule_evaluation(service, foir, expected):
    result = service._evaluate_foir_rule(foir)

    assert result.passed is expected

    if expected:
        assert result.reason is None
    else:
        assert result.reason is not None
