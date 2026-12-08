from datetime import date
from decimal import Decimal

from loan_management.models import (Customer, Loan, EligibilityAssessmentRequest)
from loan_management.exceptions import (EligibilityValidationError, InvalidEligibilityRequestError)



class EligibilityValidator:
    """
    Validate the input data required for loan eligibility assessment.
    """

    @staticmethod
    def validate(request: EligibilityAssessmentRequest) -> None:
        """
        Validate customer, loan and financial information.

        Args:
            request: Eligibility assessment request to validate.

        Raises:
            TypeError: If the request contains incorrectly typed data.
            ValueError: If the request contains invalid values.
        """

        if not isinstance(request, EligibilityAssessmentRequest):
            raise InvalidEligibilityRequestError(
                "Request must be an EligibilityAssessmentRequest instance."
            )

        type_errors = []
        value_errors = []

        # Validate customer and loan references.
        if not isinstance(request.customer, Customer):
            type_errors.append("customer must be a Customer instance.")

        if not isinstance(request.loan, Loan):
            type_errors.append("loan must be a Loan instance.")

        # Validate customer and loan relationship.
        if (
            isinstance(request.customer, Customer)
            and isinstance(request.loan, Loan)
            and request.customer.customer_id != request.loan.customer_id
        ):
            value_errors.append(
                "Customer ID must match the loan application's customer ID."
            )

        # Validate date of birth.
        if not isinstance(request.customer.date_of_birth, date):
            type_errors.append("date_of_birth must be a date instance.")

        elif request.customer.date_of_birth > date.today():
            value_errors.append("Date of birth cannot be in the future.")

        # Validate financial inputs.
        financial_inputs = {
            "monthly_income": request.monthly_income,
            "existing_monthly_obligations": (
                request.existing_monthly_obligations
            ),
            "proposed_emi": request.proposed_emi,
        }

        for field_name, value in financial_inputs.items():

            if not isinstance(value, Decimal):
                type_errors.append(
                    f"{field_name} must be a Decimal instance."
                )
                continue

            if not value.is_finite():
                value_errors.append(
                    f"{field_name} must be a finite number."
                )

            elif value < Decimal("0"):
                value_errors.append(
                    f"{field_name} cannot be negative."
                )

            elif (
                field_name in {"monthly_income", "proposed_emi"}
                and value == Decimal("0")
            ):
                value_errors.append(
                    f"{field_name} must be greater than zero."
                )

        # Raise collected validation errors.
        if type_errors:
            raise InvalidEligibilityRequestError(" ".join(type_errors))

        if value_errors:
            raise EligibilityValidationError(" ".join(value_errors))
