from decimal import Decimal
from unittest.mock import MagicMock
import pytest

from loan_management.exceptions import LoanValidationError
from loan_management.models import Loan
from loan_management.repositories import LoanRepository
from loan_management.services import LoanApplicationService


@pytest.fixture
def mock_loan_repository():
    """Provide a mocked loan repository."""

    return MagicMock(spec=LoanRepository)


@pytest.fixture
def loan_service(mock_loan_repository):
    """Provide a loan application service with an injected repository."""

    return LoanApplicationService(
        loan_repository=mock_loan_repository
    )


@pytest.fixture
def valid_loan_details():
    """Provide valid loan application details."""

    return {
        "customer_id": "CUST-123",
        "loan_amount": Decimal("500000.00"),
        "tenure_months": 36,
        "interest_rate": Decimal("12.50"),
    }


def test_create_loan_application(
    loan_service,
    mock_loan_repository,
    valid_loan_details,
):
    """Verify successful loan application creation and persistence."""

    loan = loan_service.create_loan_application(
        **valid_loan_details
    )

    assert isinstance(loan, Loan)
    assert loan.loan_application_id.startswith("LOAN-")
    assert len(loan.loan_application_id) == 17

    assert loan.customer_id == "CUST-123"
    assert loan.loan_amount == Decimal("500000.00")
    assert loan.tenure_months == 36
    assert loan.interest_rate == Decimal("12.50")

    assert mock_loan_repository.add_loan.call_count == 1
    mock_loan_repository.add_loan.assert_called_once_with(loan)


def test_create_loan_application_returns_pending_status(
    loan_service,
    valid_loan_details,
):
    """Verify that a newly created loan has PENDING status."""

    loan = loan_service.create_loan_application(
        **valid_loan_details
    )

    assert loan.status.value == "PENDING"


@pytest.mark.parametrize(
    "invalid_details",
    [
        {"loan_amount": Decimal("0")},
        {"loan_amount": Decimal("-1000")},
        {"tenure_months": 0},
        {"tenure_months": -12},
        {"interest_rate": Decimal("-5")},
        {"interest_rate": Decimal("NaN")},
    ],
)
def test_create_loan_application_with_invalid_details(
    loan_service,
    mock_loan_repository,
    valid_loan_details,
    invalid_details,
):
    """Verify that invalid applications are not persisted."""

    loan_details = {
        **valid_loan_details,
        **invalid_details,
    }

    with pytest.raises(LoanValidationError):
        loan_service.create_loan_application(
            **loan_details
        )

    mock_loan_repository.add_loan.assert_not_called()


