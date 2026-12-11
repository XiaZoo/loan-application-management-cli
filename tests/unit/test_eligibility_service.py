from datetime import date
from decimal import Decimal
from dataclasses import replace
import pytest

from loan_management.models import EligibilityAssessmentRequest
from loan_management.services import EligibilityAssessmentService
from loan_management.models import (Customer, Loan)
from loan_management.enums import (LoanStatus, EligibilityStatus)
from loan_management.exceptions import InvalidEligibilityRequestError


@pytest.fixture
def service():
    return EligibilityAssessmentService()

@pytest.fixture
def customer():
    return Customer(
            customer_id="CUST-123",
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
        monthly_income=Decimal("50000.00"),
        existing_monthly_obligations=Decimal("5000.00"),
        proposed_emi=Decimal("10000.00"),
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


def test_assess_eligibility_returns_eligible_result(
    service,
    customer,
    loan
):

    request = EligibilityAssessmentRequest(
        customer=customer,
        loan=loan,
        monthly_income=Decimal("50000.00"),
        existing_monthly_obligations=Decimal("5000.00"),
        proposed_emi=Decimal("10000.00"),
    )

    result = service.assess_eligibility(
        request,
        as_of_date=date(2026, 12, 10),
    )

    assert result.status == EligibilityStatus.ELIGIBLE
    assert result.is_eligible is True
    assert result.foir_percentage == Decimal("30.00")
    assert len(result.rule_results) == 3
    assert all(rule.passed for rule in result.rule_results)
    assert result.rejection_reasons == ()


def test_assess_eligibility_returns_ineligible_result(
    service,
    customer,
    loan,
):

    request = EligibilityAssessmentRequest(
        customer=customer,
        loan=loan,
        monthly_income=Decimal("20000.00"),
        existing_monthly_obligations=Decimal("5000.00"),
        proposed_emi=Decimal("6000.00"),
    )


    result = service.assess_eligibility(
        request,
        as_of_date=date(2026, 12, 10),
    )

    assert result.status == EligibilityStatus.INELIGIBLE
    assert result.is_eligible is False
    assert len(result.rule_results) == 3
    assert len(result.rejection_reasons) >= 1


def test_assessment_evaluates_all_rules_even_when_one_fails(
    service,
    customer,
    loan
):
    
    request = EligibilityAssessmentRequest(
            customer=customer,
            loan=loan,
            monthly_income=Decimal("20000.00"),
            existing_monthly_obligations=Decimal("5000.00"),
            proposed_emi=Decimal("6000.00"),
        )

    result = service.assess_eligibility(
        request,
        as_of_date=date(2026, 12, 10),
    )

    assert len(result.rule_results) == 3

    assert result.rule_results[0].rule_name == "Minimum Age"
    assert result.rule_results[1].rule_name == "Minimum Monthly Income"
    assert result.rule_results[2].rule_name == "Maximum FOIR"


def test_assessment_rejects_invalid_request(
    service,
):
    
    with pytest.raises(InvalidEligibilityRequestError):
        service.assess_eligibility("invalid request")


@pytest.mark.parametrize(
    (
        "date_of_birth",
        "monthly_income",
        "existing_obligations",
        "proposed_emi",
        "expected_status",
        "expected_failed_rules",
    ),
    [
        (
            date(1995, 5, 10),
            Decimal("50000.00"),
            Decimal("5000.00"),
            Decimal("10000.00"),
            EligibilityStatus.ELIGIBLE,
            0,
        ),
        (
            date(1995, 5, 10),
            Decimal("20000.00"),
            Decimal("2000.00"),
            Decimal("3000.00"),
            EligibilityStatus.INELIGIBLE,
            1,
        ),
        (
            date(1995, 5, 10),
            Decimal("40000.00"),
            Decimal("10000.00"),
            Decimal("10004.00"),
            EligibilityStatus.INELIGIBLE,
            1,
        ),
        (
            date(2010, 5, 10),
            Decimal("20000.00"),
            Decimal("10000.00"),
            Decimal("10004.00"),
            EligibilityStatus.INELIGIBLE,
            3,
        ),
    ],
)
def test_complete_eligibility_assessment_scenarios(
    service,
    customer,
    loan,
    date_of_birth,
    monthly_income,
    existing_obligations,
    proposed_emi,
    expected_status,
    expected_failed_rules,
):
    customer_with_dob = replace(
        customer,
        date_of_birth=date_of_birth,
    )

    request = EligibilityAssessmentRequest(
        customer=customer_with_dob,
        loan=loan,
        monthly_income=monthly_income,
        existing_monthly_obligations=existing_obligations,
        proposed_emi=proposed_emi,
    )

    result = service.assess_eligibility(
        request,
        as_of_date=date(2026, 12, 10),
    )

    failed_rules = [
        rule for rule in result.rule_results if not rule.passed
    ]

    assert result.status == expected_status
    assert len(result.rule_results) == 3
    assert len(failed_rules) == expected_failed_rules
    assert len(result.rejection_reasons) == expected_failed_rules
