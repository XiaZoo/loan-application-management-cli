
from decimal import Decimal

from loan_management.exceptions import LoanValidationError
from loan_management.models import Loan


class LoanValidator:
    """
    Validates loan application business attributes.
    """

    @staticmethod
    def validate(loan: Loan) -> None:
        """
        Validate the loan amount, tenure and annual interest rate.

        Args:
            loan: Loan application instance to validate.

        Raises:
            LoanValidationError: If one or more attributes are invalid.
        """

        errors = []

        # Validate loan amount
        if not isinstance(loan.loan_amount, Decimal):
            errors.append("Loan amount must be a Decimal value.")

        elif not loan.loan_amount.is_finite():
            errors.append("Loan amount must be a finite value.")

        elif loan.loan_amount <= Decimal("0"):
            errors.append("Loan amount must be greater than zero.")

        # Validate loan tenure
        if isinstance(loan.tenure_months, bool) or not isinstance(
            loan.tenure_months, int
        ):
            errors.append("Loan tenure must be an integer.")

        elif loan.tenure_months <= 0:
            errors.append("Loan tenure must be greater than zero.")

        # Validate annual interest rate
        if not isinstance(loan.interest_rate, Decimal):
            errors.append("Interest rate must be a Decimal value.")

        elif not loan.interest_rate.is_finite():
            errors.append("Interest rate must be a finite value.")

        elif loan.interest_rate < Decimal("0"):
            errors.append("Interest rate cannot be negative.")

        if errors:
            raise LoanValidationError(
                "Loan validation failed: " + " ".join(errors)
            )
