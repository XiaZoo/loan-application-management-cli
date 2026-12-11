from datetime import date
from decimal import Decimal
import pytest

from loan_management.enums import EligibilityStatus
from loan_management.exceptions import (EligibilityValidationError, InvalidEligibilityRequestError)
from loan_management.models import (Customer, Loan, EligibilityAssessmentRequest)

from loan_management.services import EligibilityAssessmentService


@pytest.fixture
def assessment_service():
    return EligibilityAssessmentService()


@pytest.fixture
def integration_customer():
    return Customer(
        customer_id="CUST-INT-001",
        full_name="Integration Test Customer",
        email="integration@example.com",
        phone_number="9876543210",
        date_of_birth=date(1995, 5, 10),
        address="Bhubaneswar, Odisha",
    )


@pytest.fixture
def integration_loan():
    return Loan(
        loan_application_id="LOAN-INT-001",
        customer_id="CUST-INT-001",
        loan_amount=Decimal("500000.00"),
        tenure_months=60,
        interest_rate=Decimal("12.00"),
    )


@pytest.fixture
def build_assessment_request(
    integration_customer,
    integration_loan,
):
    def _build_request(
        monthly_income=Decimal("50000.00"),
        existing_obligations=Decimal("5000.00"),
        proposed_emi=Decimal("10000.00"),
    ):
        return EligibilityAssessmentRequest(
            customer=integration_customer,
            loan=integration_loan,
            monthly_income=monthly_income,
            existing_monthly_obligations=existing_obligations,
            proposed_emi=proposed_emi,
        )

    return _build_request


def test_complete_eligibility_assessment_workflow(
    assessment_service,
    build_assessment_request,
):
    request = build_assessment_request()

    result = assessment_service.assess_eligibility(
        request,
        as_of_date=date(2026, 12, 11),
    )

    assert result.customer_id == "CUST-INT-001"
    assert result.loan_application_id == "LOAN-INT-001"

    assert result.status == EligibilityStatus.ELIGIBLE
    assert result.is_eligible is True

    assert result.foir_percentage == Decimal("30.00")

    assert len(result.rule_results) == 3
    assert all(rule.passed for rule in result.rule_results)

    assert result.rejection_reasons == ()


def test_complete_workflow_returns_multiple_rejection_reasons(
    assessment_service,
    build_assessment_request,
):
    request = build_assessment_request(
        monthly_income=Decimal("20000.00"),
        existing_obligations=Decimal("5000.00"),
        proposed_emi=Decimal("6000.00"),
    )

    result = assessment_service.assess_eligibility(
        request,
        as_of_date=date(2026, 12, 11),
    )

    assert result.status == EligibilityStatus.INELIGIBLE
    assert result.is_eligible is False

    assert result.foir_percentage == Decimal("55.00")

    failed_rules = [
        rule for rule in result.rule_results if not rule.passed
    ]

    assert len(failed_rules) == 2
    assert len(result.rejection_reasons) == 2


def test_workflow_rejects_customer_loan_id_mismatch(
    assessment_service,
    integration_customer,
    build_assessment_request,
):
    mismatched_loan = Loan(
        loan_application_id="LOAN-INT-002",
        customer_id="CUST-DIFFERENT",
        loan_amount=Decimal("500000.00"),
        tenure_months=60,
        interest_rate=Decimal("12.00"),
    )

    request = EligibilityAssessmentRequest(
        customer=integration_customer,
        loan=mismatched_loan,
        monthly_income=Decimal("50000.00"),
        existing_monthly_obligations=Decimal("5000.00"),
        proposed_emi=Decimal("10000.00"),
    )

    with pytest.raises(EligibilityValidationError):
        assessment_service.assess_eligibility(
            request,
            as_of_date=date(2026, 12, 11),
        )


def test_workflow_rejects_invalid_financial_input(
    assessment_service,
    build_assessment_request,
):
    request = build_assessment_request(
        monthly_income=Decimal("0.00"),
    )

    with pytest.raises(EligibilityValidationError):
        assessment_service.assess_eligibility(
            request,
            as_of_date=date(2026, 12, 11),
        )


def test_workflow_rejects_invalid_request_object(
    assessment_service,
):
    with pytest.raises(InvalidEligibilityRequestError):
        assessment_service.assess_eligibility(
            request=None,
            as_of_date=date(2026, 12, 11),
        )


def test_complete_workflow_accepts_exact_maximum_foir(
    assessment_service,
    build_assessment_request,
):
    request = build_assessment_request(
        monthly_income=Decimal("40000.00"),
        existing_obligations=Decimal("10000.00"),
        proposed_emi=Decimal("10000.00"),
    )

    result = assessment_service.assess_eligibility(
        request,
        as_of_date=date(2026, 12, 11),
    )

    assert result.foir_percentage == Decimal("50.00")
    assert result.status == EligibilityStatus.ELIGIBLE
    assert result.is_eligible is True

