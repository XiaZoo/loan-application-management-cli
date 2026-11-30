from decimal import Decimal
from unittest.mock import MagicMock, patch
import pytest

from loan_management.exceptions import LoanValidationError
from loan_management.models import Loan
from loan_management.repositories import LoanRepository
from loan_management.services import LoanApplicationService
from loan_management.services import CustomerService
from loan_management.exceptions import CustomerNotFoundError


@pytest.fixture
def mock_loan_repository():
    """Provide a mocked loan repository."""

    return MagicMock(spec=LoanRepository)

@pytest.fixture
def mock_customer_service():

    """Provide a mock customer service"""

    return MagicMock(spec=CustomerService)


@pytest.fixture
def loan_service(mock_loan_repository, mock_customer_service):
    """Provide a loan application service with an injected repository."""

    return LoanApplicationService(
        loan_repository=mock_loan_repository,
        customer_service=mock_customer_service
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

@patch("loan_management.services.loan_application_service.generate_loan_application_id", return_value="LOAN-123456789ABC")

def test_create_loan_application(
    mock_loan_application_id_generator,
    loan_service,
    mock_loan_repository,
    mock_customer_service,
    valid_loan_details,
):
    """Verify successful loan application creation and persistence."""

    mock_customer_service.get_customer_by_id.return_value = MagicMock()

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
    assert loan.loan_application_id == "LOAN-123456789ABC"

    mock_customer_service.get_customer_by_id.assert_called_once_with("CUST-123")

    mock_loan_application_id_generator.assert_called_once()

    assert mock_loan_repository.add_loan.call_count == 1
    mock_loan_repository.add_loan.assert_called_once_with(loan)



def test_create_loan_application_with_nonexistent_customer(
    loan_service,
    mock_customer_service,
    mock_loan_repository,
    valid_loan_details,
):
    """Verify that loan creation fails when the customer doesn't exist."""

    mock_customer_service.get_customer_by_id.return_value = None

    with pytest.raises(CustomerNotFoundError) as exc_info:
        loan_service.create_loan_application(
            **valid_loan_details
        )

    assert "CUST-123" in str(exc_info.value)

    mock_loan_repository.add_loan.assert_not_called()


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
    mock_customer_service,
    valid_loan_details,
    invalid_details,
):
    """Verify that invalid applications are not persisted."""

    mock_customer_service.get_customer_by_id.return_value = MagicMock()

    loan_details = {
        **valid_loan_details,
        **invalid_details,
    }


    with pytest.raises(LoanValidationError):
        loan_service.create_loan_application(
            **loan_details
        )

    mock_loan_repository.add_loan.assert_not_called()


