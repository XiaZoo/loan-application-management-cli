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



def test_get_all_loan_applications(loan_service, mock_loan_repository):
    """Verify that all loan applications are retrieved."""

    expected_loans = [
        Loan(
            loan_application_id="LOAN-123",
            customer_id="CUST-123",
            loan_amount=Decimal("500000"),
            tenure_months=36,
            interest_rate=Decimal("12.50"),
        ),
        Loan(
            loan_application_id="LOAN-456",
            customer_id="CUST-456",
            loan_amount=Decimal("300000"),
            tenure_months=24,
            interest_rate=Decimal("10.50"),
        ),
    ]

    mock_loan_repository.get_all_loans.return_value = expected_loans

    loans = loan_service.get_all_loan_applications()

    assert loans == expected_loans
    assert len(loans) == 2

    mock_loan_repository.get_all_loans.assert_called_once()


def test_get_all_loan_applications_when_empty(loan_service, mock_loan_repository):
    """Verify that an empty list is returned when no loans exist."""

    mock_loan_repository.get_all_loans.return_value = []

    loans = loan_service.get_all_loan_applications()

    assert loans == []

    mock_loan_repository.get_all_loans.assert_called_once()


def test_get_loan_application_by_id(loan_service, mock_loan_repository):
    """Verify that a loan application can be retrieved by ID."""

    expected_loan = Loan(
        loan_application_id="LOAN-123",
        customer_id="CUST-123",
        loan_amount=Decimal("500000"),
        tenure_months=36,
        interest_rate=Decimal("12.50"),
    )

    mock_loan_repository.get_loan_by_id.return_value = expected_loan

    loan = loan_service.get_loan_application_by_id("LOAN-123")

    assert loan == expected_loan

    mock_loan_repository.get_loan_by_id.assert_called_once_with("LOAN-123")


def test_get_loan_application_by_id_not_found(loan_service, mock_loan_repository):
    """Verify that None is returned when a loan ID doesn't exist."""

    mock_loan_repository.get_loan_by_id.return_value = None

    loan = loan_service.get_loan_application_by_id("LOAN-999")

    assert loan is None

    mock_loan_repository.get_loan_by_id.assert_called_once_with("LOAN-999")


def test_get_customer_loan_applications(loan_service, mock_loan_repository):
    """Verify that all applications belonging to a customer are retrieved."""

    expected_loans = [
        Loan(
            loan_application_id="LOAN-123",
            customer_id="CUST-123",
            loan_amount=Decimal("500000"),
            tenure_months=36,
            interest_rate=Decimal("12.50"),
        ),
        Loan(
            loan_application_id="LOAN-456",
            customer_id="CUST-123",
            loan_amount=Decimal("300000"),
            tenure_months=24,
            interest_rate=Decimal("10.50"),
        ),
    ]

    mock_loan_repository.get_loans_by_customer_id.return_value = (expected_loans)

    loans = loan_service.get_customer_loan_applications("CUST-123")

    assert loans == expected_loans
    assert len(loans) == 2

    mock_loan_repository.get_loans_by_customer_id.assert_called_once_with("CUST-123")


def test_get_customer_loan_applications_when_empty(loan_service, mock_loan_repository):
    """Verify that an empty list is returned when a customer has no loans."""

    mock_loan_repository.get_loans_by_customer_id.return_value = []

    loans = loan_service.get_customer_loan_applications("CUST-999")

    assert loans == []

    mock_loan_repository.get_loans_by_customer_id.assert_called_once_with("CUST-999")