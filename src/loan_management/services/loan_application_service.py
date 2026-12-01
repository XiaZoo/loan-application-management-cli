from decimal import Decimal
from dataclasses import replace

from loan_management.models import Loan
from loan_management.repositories import LoanRepository
from loan_management.services import CustomerService
from loan_management.utils import generate_loan_application_id
from loan_management.validators import LoanValidator
from loan_management.exceptions import (CustomerNotFoundError, LoanNotFoundError, InvalidLoanStatusTransitionError)
from loan_management.enums import LoanStatus



ALLOWED_STATUS_TRANSITIONS: dict[LoanStatus, frozenset[LoanStatus]] = {

    LoanStatus.PENDING: frozenset({
        LoanStatus.APPROVED,
        LoanStatus.REJECTED
    }),
    LoanStatus.APPROVED: frozenset(),
    LoanStatus.REJECTED: frozenset()
}


class LoanApplicationService:
    """
    Handles loan application creation and coordinates related operations.
    """

    def __init__(self, loan_repository: LoanRepository | None, customer_service: CustomerService | None) -> None:
        """
        Initialize the loan application service.

        Args:
            loan_repository: Repository responsible for loan persistence.
        """

        self.customer_service = customer_service or CustomerService()
        self.loan_repository = loan_repository or LoanRepository()

    def create_loan_application(
        self,
        customer_id: str,
        loan_amount: Decimal,
        tenure_months: int,
        interest_rate: Decimal,
    ) -> Loan:
        """
        Create, validate and persist a loan application.

        Args:
            customer_id: ID of the customer submitting the application.
            loan_amount: Requested loan principal amount.
            tenure_months: Requested loan tenure in months.
            interest_rate: Annual interest rate.

        Returns:
            Loan: The successfully created loan application.

        Raises:
            CustomerNotFoundError: If the customer does not exist.
            LoanValidationError: If the loan application is invalid.
            LoanRepositoryError: If loan persistence fails.
        """

        customer = self.customer_service.get_customer_by_id(customer_id)

        if customer is None:
            raise CustomerNotFoundError(f"Customer with ID '{customer_id}' does not exist")


        loan_id = generate_loan_application_id()

        loan = Loan(
            loan_application_id=loan_id,
            customer_id=customer_id,
            loan_amount=loan_amount,
            tenure_months=tenure_months,
            interest_rate=interest_rate,
        )

        LoanValidator.validate(loan)

        self.loan_repository.add_loan(loan)

        return loan


    
    def get_all_loan_applications(self) -> list[Loan]:
        """
        Retrieve all loan applications.

        Returns:
            list[Loan]: All persisted loan applications.
        """

        return self.loan_repository.get_all_loans()

    def get_loan_application_by_id(self, loan_application_id: str) -> Loan | None:
        """
        Retrieve a loan application using its unique ID.

        Args:
            loan_application_id: Unique loan application identifier.

        Returns:
            Loan | None: Matching loan application, or None if not found.
        """

        return self.loan_repository.get_loan_by_id(loan_application_id)

    def get_customer_loan_applications(self, customer_id: str) -> list[Loan]:
        """
        Retrieve all loan applications belonging to a customer.

        Args:
            customer_id: Unique customer identifier.

        Returns:
            list[Loan]: Loan applications associated with the customer.
        """

        return self.loan_repository.get_loans_by_customer_id(customer_id)

    
    def update_loan_application_status(
        self,
        loan_application_id: str,
        new_status: LoanStatus,
    ) -> Loan:
        """
        Update the status of an existing loan application.

        Args:
            loan_application_id: Unique loan application identifier.
            new_status: Requested status for the loan application.

        Returns:
            Loan: Updated loan application.

        Raises:
            LoanNotFoundError: If the loan application does not exist.
            InvalidLoanStatusTransitionError: If the requested transition
                                            violates lifecycle rules.
            LoanRepositoryError: If persistence of the updated loan fails.
            TypeError: If new_status is not a LoanStatus instance.
        """

        if not isinstance(new_status, LoanStatus):
            raise TypeError("new_status must be a LoanStatus instance.")

        # Retrieve the existing loan application.
        loan = self.loan_repository.get_loan_by_id(loan_application_id)

        if loan is None:
            raise LoanNotFoundError(
                f"Loan application with ID '{loan_application_id}' does not exist."
            )

        # Validate the requested status transition.
        allowed_statuses = ALLOWED_STATUS_TRANSITIONS[loan.status]

        if new_status not in allowed_statuses:
            raise InvalidLoanStatusTransitionError(
                f"Cannot transition loan application from "
                f"'{loan.status.value}' to '{new_status.value}'."
            )

        # Create a new Loan instance with the updated status.
        updated_loan = replace(
            loan,
            status=new_status,
        )

        # Persist the updated loan application.
        self.loan_repository.update_loan(updated_loan)

        return updated_loan
