from decimal import Decimal
import pytest

from loan_management.enums import LoanStatus
from loan_management.exceptions import (CustomerNotFoundError, InvalidLoanStatusTransitionError, LoanNotFoundError, LoanValidationError)
from loan_management.repositories import (CustomerRepository, LoanRepository)
from loan_management.services import (CustomerService, LoanApplicationService)


def test_complete_loan_application_workflow(
    build_customer,
    customer_service,
    loan_application_service,
    customer_repository,
    loan_repository,
):
    """Verify the complete customer-to-loan application workflow."""

    # Arrange: build customer details.

    customer = build_customer()

    # Act 1: register customer.

    registered_customer = customer_service.register_customer(customer)

    # Assert 1: verify customer registration.

    assert registered_customer.customer_id.startswith("CUST-")

    # Act 2: create loan application.

    loan = loan_application_service.create_loan_application(
        customer_id=registered_customer.customer_id,
        loan_amount=Decimal("500000.00"),
        tenure_months=36,
        interest_rate=Decimal("12.50"),
    )

    # Assert 2: verify loan application creation.

    assert loan.loan_application_id.startswith("LOAN-")
    assert loan.customer_id == registered_customer.customer_id
    assert loan.status == LoanStatus.PENDING

    assert customer_repository.file_path.exists()
    assert loan_repository.file_path.exists()

    # Act 3: retrieve loan by application ID.

    retrieved_loan = loan_application_service.get_loan_application_by_id(
        loan.loan_application_id
    )

    # Assert 3: verify loan retrieval.

    assert retrieved_loan == loan

    # Act 4: retrieve customer loan applications.

    customer_loans = (
        loan_application_service.get_customer_loan_applications(
            registered_customer.customer_id
        )
    )

    # Assert 4: verify customer-loan association.

    assert len(customer_loans) == 1
    assert loan in customer_loans

    # Act 5: update loan application status.

    updated_loan = loan_application_service.update_loan_application_status(
        loan_application_id=loan.loan_application_id,
        new_status=LoanStatus.APPROVED,
    )

    # Assert 5: verify status update.

    assert updated_loan.status == LoanStatus.APPROVED

    # Act 6: initialize fresh repository and service instances.

    new_customer_repository = CustomerRepository(
        file_path=customer_repository.file_path
    )

    new_loan_repository = LoanRepository(
        file_path=loan_repository.file_path
    )

    new_customer_service = CustomerService(
        repository=new_customer_repository
    )

    new_loan_service = LoanApplicationService(
        loan_repository=new_loan_repository,
        customer_service=new_customer_service,
    )

    # Assert 6: verify persistence across service instances.

    persisted_customer = new_customer_service.get_customer_by_id(
        registered_customer.customer_id
    )

    persisted_loan = new_loan_service.get_loan_application_by_id(
        loan.loan_application_id
    )

    assert persisted_customer == registered_customer
    assert persisted_loan == updated_loan
    assert persisted_loan.status == LoanStatus.APPROVED




def test_customer_loan_association(
    build_customer,
    customer_service,
    loan_application_service,
):
    """Verify that loan applications are associated with correct customers."""

    # Arrange: register two customers.

    customer1 = customer_service.register_customer(
        build_customer()
    )

    customer2 = customer_service.register_customer(
        build_customer(
            full_name="Amit Kumar",
            email="amit@example.com",
            phone_number="8765432109",
        )
    )

    # Act: create loan applications for both customers.

    loan1 = loan_application_service.create_loan_application(
        customer_id=customer1.customer_id,
        loan_amount=Decimal("500000"),
        tenure_months=36,
        interest_rate=Decimal("12.50"),
    )

    loan2 = loan_application_service.create_loan_application(
        customer_id=customer2.customer_id,
        loan_amount=Decimal("300000"),
        tenure_months=24,
        interest_rate=Decimal("10.50"),
    )

    # Assert: retrieve loans belonging to each customer.

    customer1_loans = (
        loan_application_service.get_customer_loan_applications(
            customer1.customer_id
        )
    )

    customer2_loans = (
        loan_application_service.get_customer_loan_applications(
            customer2.customer_id
        )
    )

    assert len(customer1_loans) == 1
    assert len(customer2_loans) == 1

    assert customer1_loans[0] == loan1
    assert customer2_loans[0] == loan2

    assert all(
        loan.customer_id == customer1.customer_id
        for loan in customer1_loans
    )

    assert all(
        loan.customer_id == customer2.customer_id
        for loan in customer2_loans
    )


def test_loan_application_with_nonexistent_customer(
    loan_application_service,
):
    """Verify that applications cannot be created for nonexistent customers."""

    with pytest.raises(CustomerNotFoundError):
        loan_application_service.create_loan_application(
            customer_id="CUST-NOT-FOUND",
            loan_amount=Decimal("500000"),
            tenure_months=36,
            interest_rate=Decimal("12.50"),
        )

    assert loan_application_service.get_all_loan_applications() == []


def test_invalid_loan_application_does_not_persist(
    build_customer,
    customer_service,
    loan_application_service,
    loan_repository,
):
    """Verify that invalid loan details are rejected without persistence."""

    customer = customer_service.register_customer(
        build_customer()
    )

    with pytest.raises(LoanValidationError):
        loan_application_service.create_loan_application(
            customer_id=customer.customer_id,
            loan_amount=Decimal("-500000"),
            tenure_months=36,
            interest_rate=Decimal("12.50"),
        )

    assert loan_application_service.get_all_loan_applications() == []
    assert not loan_repository.file_path.exists()


def test_update_nonexistent_loan_application(
    loan_application_service,
):
    """Verify that status updates fail for nonexistent applications."""

    with pytest.raises(LoanNotFoundError):
        loan_application_service.update_loan_application_status(
            loan_application_id="LOAN-NOT-FOUND",
            new_status=LoanStatus.APPROVED,
        )


def test_invalid_loan_status_transition(
    build_customer,
    customer_service,
    loan_application_service,
):
    """Verify that terminal loan statuses cannot be changed."""

    customer = customer_service.register_customer(
        build_customer()
    )

    loan = loan_application_service.create_loan_application(
        customer_id=customer.customer_id,
        loan_amount=Decimal("500000"),
        tenure_months=36,
        interest_rate=Decimal("12.50"),
    )

    # First transition: PENDING -> APPROVED.

    approved_loan = loan_application_service.update_loan_application_status(
        loan_application_id=loan.loan_application_id,
        new_status=LoanStatus.APPROVED,
    )

    assert approved_loan.status == LoanStatus.APPROVED

    # Second transition: APPROVED -> REJECTED (not permitted).

    with pytest.raises(InvalidLoanStatusTransitionError):
        loan_application_service.update_loan_application_status(
            loan_application_id=loan.loan_application_id,
            new_status=LoanStatus.REJECTED,
        )

    # Verify that the persisted status remains APPROVED.

    persisted_loan = loan_application_service.get_loan_application_by_id(
        loan.loan_application_id
    )

    assert persisted_loan is not None
    assert persisted_loan.status == LoanStatus.APPROVED
