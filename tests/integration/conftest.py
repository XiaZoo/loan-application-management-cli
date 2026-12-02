from datetime import date
from typing import Callable
import pytest

from loan_management.models import Customer
from loan_management.repositories import (CustomerRepository, LoanRepository)
from loan_management.services import (CustomerService, LoanApplicationService)


@pytest.fixture
def customer_repository(tmp_path):
    """Provide a customer repository with temporary JSON storage."""

    file_path = tmp_path / "customers.json"

    return CustomerRepository(file_path=file_path)


@pytest.fixture
def loan_repository(tmp_path):
    """Provide a loan repository with temporary JSON storage."""

    file_path = tmp_path / "loans.json"

    return LoanRepository(file_path=file_path)


@pytest.fixture
def customer_service(customer_repository):
    """Provide a customer service with a real repository."""

    return CustomerService(repository=customer_repository)


@pytest.fixture
def loan_application_service(
    loan_repository,
    customer_service,
):
    """
    Provide a loan application service with real dependencies.

    The customer service is injected to ensure that loan applications
    use the same temporary customer storage.
    """

    return LoanApplicationService(
        loan_repository=loan_repository,
        customer_service=customer_service,
    )


@pytest.fixture
def build_customer() -> Callable[..., Customer]:
    """Provide a reusable customer factory for integration tests."""

    def _build_customer(
        full_name: str = "Rahul Sharma",
        email: str = "rahul@example.com",
        phone_number: str = "9876543210",
    ) -> Customer:
        return Customer(
            customer_id="",
            full_name=full_name,
            email=email,
            phone_number=phone_number,
            date_of_birth=date(1995, 5, 17),
            address="Bhubaneswar, Odisha",
        )

    return _build_customer
