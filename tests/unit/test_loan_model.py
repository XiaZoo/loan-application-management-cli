from datetime import datetime, timezone
from decimal import Decimal

from loan_management.enums import LoanStatus
from loan_management.models import Loan


def test_create_loan_with_required_attributes():
    """Verify that a Loan instance is created with the supplied attributes."""

    loan = Loan(
        loan_application_id="LOAN-123",
        customer_id="CUST-123",
        loan_amount=Decimal("500000.00"),
        tenure_months=36,
        interest_rate=Decimal("12.50"),
    )

    assert loan.loan_application_id == "LOAN-123"
    assert loan.customer_id == "CUST-123"
    assert loan.loan_amount == Decimal("500000.00")
    assert loan.tenure_months == 36
    assert loan.interest_rate == Decimal("12.50")


def test_loan_status_defaults_to_pending():
    """Verify that a newly created loan application has PENDING status."""

    loan = Loan(
        loan_application_id="LOAN-123",
        customer_id="CUST-123",
        loan_amount=Decimal("500000.00"),
        tenure_months=36,
        interest_rate=Decimal("12.50"),
    )

    assert loan.status == LoanStatus.PENDING


def test_loan_created_at_is_timezone_aware():
    """Verify that the creation timestamp is timezone-aware UTC."""

    loan = Loan(
        loan_application_id="LOAN-123",
        customer_id="CUST-123",
        loan_amount=Decimal("500000.00"),
        tenure_months=36,
        interest_rate=Decimal("12.50"),
    )

    assert isinstance(loan.created_at, datetime)
    assert loan.created_at.tzinfo is not None
    assert loan.created_at.utcoffset().total_seconds() == 0


def test_loan_accepts_custom_status():
    """Verify that a Loan instance accepts an explicitly supplied status."""

    loan = Loan(
        loan_application_id="LOAN-123",
        customer_id="CUST-123",
        loan_amount=Decimal("500000.00"),
        tenure_months=36,
        interest_rate=Decimal("12.50"),
        status=LoanStatus.APPROVED,
    )

    assert loan.status == LoanStatus.APPROVED


def test_loan_accepts_custom_created_at():
    """Verify that a Loan instance accepts an explicitly supplied timestamp."""

    custom_timestamp = datetime(
        2026, 11, 30, 10, 30, tzinfo=timezone.utc
    )

    loan = Loan(
        loan_application_id="LOAN-123",
        customer_id="CUST-123",
        loan_amount=Decimal("500000.00"),
        tenure_months=36,
        interest_rate=Decimal("12.50"),
        created_at=custom_timestamp,
    )

    assert loan.created_at == custom_timestamp
