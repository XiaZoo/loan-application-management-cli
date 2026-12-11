from datetime import date
from decimal import Decimal
import pytest

from loan_management.models import (EligibilityAssessmentRequest, Customer, Loan)
from loan_management.enums import (EligibilityStatus, LoanStatus)
from loan_management.services import EligibilityAssessmentService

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
def service():
    return EligibilityAssessmentService()

def test_assessment_result_contains_complete_rule_outcomes(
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

    # Verify assessment identifiers
    assert result.customer_id == customer.customer_id
    assert result.loan_application_id == loan.loan_application_id

    # Verify overall assessment status
    assert result.status == EligibilityStatus.INELIGIBLE

    # Verify FOIR
    assert result.foir_percentage == Decimal("55.00")

    # Verify all individual rule outcomes are available
    assert len(result.rule_results) == 3

    # Verify rejection reasons are derived correctly
    assert len(result.rejection_reasons) == 2
