from decimal import Decimal

from loan_management.models import Loan
from loan_management.repositories import LoanRepository
from loan_management.utils import generate_loan_application_id
from loan_management.validators import LoanValidator


class LoanApplicationService:
    """
    Handles loan application creation and coordinates related operations.
    """

    def __init__(self, loan_repository: LoanRepository | None) -> None:
        """
        Initialize the loan application service.

        Args:
            loan_repository: Repository responsible for loan persistence.
        """

        self._loan_repository = loan_repository or LoanRepository()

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
            LoanValidationError: If the loan application is invalid.
            LoanRepositoryError: If loan persistence fails.
        """

        loan_id = generate_loan_application_id()

        loan = Loan(
            loan_application_id= loan_id,
            customer_id=customer_id,
            loan_amount=loan_amount,
            tenure_months=tenure_months,
            interest_rate=interest_rate,
        )

        LoanValidator.validate(loan)

        self._loan_repository.add_loan(loan)

        return loan
