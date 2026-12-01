import json
from datetime import datetime, timezone
from decimal import Decimal
import pytest
from dataclasses import replace

from loan_management.enums import LoanStatus
from loan_management.exceptions import LoanRepositoryError
from loan_management.models import Loan
from loan_management.repositories import LoanRepository


@pytest.fixture
def sample_loan():
    """Provide a sample loan application for repository tests."""

    return Loan(
        loan_application_id="LOAN-123",
        customer_id="CUST-123",
        loan_amount=Decimal("500000.50"),
        tenure_months=36,
        interest_rate=Decimal("12.50"),
        status=LoanStatus.PENDING,
        created_at=datetime(2026, 11, 30, 10, 30, tzinfo=timezone.utc),
    )


@pytest.fixture
def loan_repository(tmp_path):
    """Provide a repository using temporary JSON storage."""

    file_path = tmp_path / "loans.json"

    return LoanRepository(file_path)


def test_add_loan(loan_repository, sample_loan):
    """Verify that a loan application is persisted."""

    loan_repository.add_loan(sample_loan)

    loans = loan_repository.get_all_loans()

    assert len(loans) == 1
    assert loans[0] == sample_loan


def test_get_loan_by_id(loan_repository, sample_loan):
    """Verify that a loan can be retrieved using its ID."""

    loan_repository.add_loan(sample_loan)

    retrieved_loan = loan_repository.get_loan_by_id("LOAN-123")

    assert retrieved_loan == sample_loan


def test_get_loan_by_id_not_found(loan_repository):
    """Verify that a missing loan ID returns None."""

    retrieved_loan = loan_repository.get_loan_by_id("LOAN-999")

    assert retrieved_loan is None


def test_get_all_loans(loan_repository, sample_loan):
    """Verify that all persisted loan applications are returned."""

    second_loan = Loan(
        loan_application_id="LOAN-456",
        customer_id="CUST-456",
        loan_amount=Decimal("300000"),
        tenure_months=24,
        interest_rate=Decimal("10.50"),
    )

    loan_repository.add_loan(sample_loan)
    loan_repository.add_loan(second_loan)

    loans = loan_repository.get_all_loans()

    assert len(loans) == 2
    assert sample_loan in loans
    assert second_loan in loans


def test_get_loans_by_customer_id(loan_repository, sample_loan):
    """Verify that loans can be filtered by customer ID."""

    second_loan = Loan(
        loan_application_id="LOAN-456",
        customer_id="CUST-123",
        loan_amount=Decimal("300000"),
        tenure_months=24,
        interest_rate=Decimal("10.50"),
    )

    third_loan = Loan(
        loan_application_id="LOAN-789",
        customer_id="CUST-999",
        loan_amount=Decimal("200000"),
        tenure_months=12,
        interest_rate=Decimal("9.50"),
    )

    loan_repository.add_loan(sample_loan)
    loan_repository.add_loan(second_loan)
    loan_repository.add_loan(third_loan)

    customer_loans = loan_repository.get_loans_by_customer_id("CUST-123")

    assert len(customer_loans) == 2
    assert all(loan.customer_id == "CUST-123" for loan in customer_loans)


def test_get_loans_by_customer_id_not_found(loan_repository):
    """Verify that a customer without loans receives an empty list."""

    loans = loan_repository.get_loans_by_customer_id("CUST-999")

    assert loans == []


def test_get_all_loans_when_file_doesnot_exist(loan_repository):
    """Verify that a missing storage file is treated as empty storage."""

    loans = loan_repository.get_all_loans()

    assert loans == []


def test_loan_persistence_across_repository_instances(
    tmp_path,
    sample_loan,
):
    """Verify that loan data persists across repository instances."""

    file_path = tmp_path / "loans.json"

    first_repository = LoanRepository(file_path)
    first_repository.add_loan(sample_loan)

    second_repository = LoanRepository(file_path)

    retrieved_loan = second_repository.get_loan_by_id("LOAN-123")

    assert retrieved_loan == sample_loan


def test_duplicate_loan_application_id_raises_error(
    loan_repository,
    sample_loan,
):
    """Verify that duplicate loan application IDs are rejected."""

    loan_repository.add_loan(sample_loan)

    with pytest.raises(LoanRepositoryError):
        loan_repository.add_loan(sample_loan)


def test_malformed_json_raises_repository_error(
    loan_repository,
):
    """Verify that malformed JSON raises LoanRepositoryError."""

    loan_repository.file_path.write_text(
        "{ invalid json ",
        encoding="utf-8",
    )

    with pytest.raises(LoanRepositoryError):
        loan_repository.get_all_loans()


def test_invalid_json_structure_raises_repository_error(
    loan_repository,
):
    """Verify that a non-list JSON structure raises an error."""

    loan_repository.file_path.write_text(
        json.dumps({"loan_application_id": "LOAN-123"}),
        encoding="utf-8",
    )

    with pytest.raises(LoanRepositoryError):
        loan_repository.get_all_loans()


def test_invalid_loan_record_raises_repository_error(
    loan_repository,
):
    """Verify that an incomplete loan record raises an error."""

    loan_repository.file_path.write_text(
        json.dumps(["invalid-loan-record"]),
        encoding="utf-8",
    )

    with pytest.raises(LoanRepositoryError):
        loan_repository.get_all_loans()



def test_update_loan(loan_repository, sample_loan):
    """Verify that an existing loan application can be updated."""

    loan_repository.add_loan(sample_loan)

    updated_loan = replace(
        sample_loan,
        status=LoanStatus.APPROVED,
    )

    loan_repository.update_loan(updated_loan)

    retrieved_loan = loan_repository.get_loan_by_id("LOAN-123")

    assert retrieved_loan is not None
    assert retrieved_loan.status == LoanStatus.APPROVED
    assert retrieved_loan.loan_application_id == "LOAN-123"


def test_update_loan_does_not_create_duplicate_records(
    loan_repository,
    sample_loan,
):
    """Verify that updating a loan does not create duplicate records."""

    loan_repository.add_loan(sample_loan)

    updated_loan = replace(
        sample_loan,
        status=LoanStatus.APPROVED,
    )

    loan_repository.update_loan(updated_loan)

    loans = loan_repository.get_all_loans()

    assert len(loans) == 1
    assert loans[0].status == LoanStatus.APPROVED


def test_update_nonexistent_loan_raises_error(
    loan_repository,
    sample_loan,
):
    """Verify that updating a nonexistent loan raises an error."""

    with pytest.raises(LoanRepositoryError):
        loan_repository.update_loan(sample_loan)

    assert loan_repository.get_all_loans() == []

