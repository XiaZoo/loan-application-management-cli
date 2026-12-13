from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class RepaymentInstallment:
    """
    Represent an individual loan repayment installment.

    Stores the installment-level breakdown of principal,
    interest, payment amount, and outstanding balance.
    """

    installment_number: int
    due_date: date
    opening_balance: Decimal
    installment_amount: Decimal
    interest_component: Decimal
    principal_component: Decimal
    closing_balance: Decimal

    def __post_init__(self) -> None:
        """Validate the structural and financial consistency of an installment."""

        if (
            isinstance(self.installment_number, bool)
            or not isinstance(self.installment_number, int)
        ):
            raise TypeError("Installment number must be an integer.")

        if self.installment_number <= 0:
            raise ValueError("Installment number must be positive.")

        if not isinstance(self.due_date, date):
            raise TypeError("Due date must be a date instance.")

        monetary_fields = {
            "opening_balance": self.opening_balance,
            "installment_amount": self.installment_amount,
            "interest_component": self.interest_component,
            "principal_component": self.principal_component,
            "closing_balance": self.closing_balance,
        }

        for field_name, value in monetary_fields.items():
            if not isinstance(value, Decimal):
                raise TypeError(
                    f"{field_name} must be a Decimal instance."
                )

            if not value.is_finite():
                raise ValueError(
                    f"{field_name} must be a finite Decimal value."
                )

            if value < Decimal("0.00"):
                raise ValueError(
                    f"{field_name} cannot be negative."
                )

        if self.opening_balance <= Decimal("0.00"):
            raise ValueError("Opening balance must be positive.")

        if self.installment_amount <= Decimal("0.00"):
            raise ValueError("Installment amount must be positive.")

        if self.principal_component <= Decimal("0.00"):
            raise ValueError("Principal component must be positive.")

        if (
            self.installment_amount
            != self.principal_component + self.interest_component
        ):
            raise ValueError(
                "Installment amount must equal principal "
                "component plus interest component."
            )

        if (
            self.closing_balance
            != self.opening_balance - self.principal_component
        ):
            raise ValueError(
                "Closing balance must equal opening balance "
                "minus principal component."
            )


@dataclass
class RepaymentSchedule:
    """
    Represent the complete repayment schedule of a loan application.

    Contains loan-level repayment information and all generated
    installments, along with calculated repayment summary properties.
    """

    loan_application_id: str
    loan_amount: Decimal
    interest_rate: Decimal
    tenure_months: int
    regular_emi: Decimal
    installments: tuple[RepaymentInstallment, ...]

    def __post_init__(self) -> None:
        """Validate the repayment schedule's structure and consistency."""

        if not isinstance(self.loan_application_id, str):
            raise TypeError("Loan application ID must be a string.")

        if not self.loan_application_id.strip():
            raise ValueError("Loan application ID cannot be empty.")

        monetary_fields = {
            "loan_amount": self.loan_amount,
            "interest_rate": self.interest_rate,
            "regular_emi": self.regular_emi,
        }

        for field_name, value in monetary_fields.items():
            if not isinstance(value, Decimal):
                raise TypeError(
                    f"{field_name} must be a Decimal instance."
                )

            if not value.is_finite():
                raise ValueError(
                    f"{field_name} must be a finite Decimal value."
                )

        if self.loan_amount <= Decimal("0.00"):
            raise ValueError("Loan amount must be positive.")

        if self.interest_rate < Decimal("0.00"):
            raise ValueError("Interest rate cannot be negative.")

        if self.regular_emi <= Decimal("0.00"):
            raise ValueError("Regular EMI must be positive.")

        if (
            isinstance(self.tenure_months, bool)
            or not isinstance(self.tenure_months, int)
        ):
            raise TypeError("Tenure must be an integer.")

        if self.tenure_months <= 0:
            raise ValueError("Tenure must be positive.")

        if not isinstance(self.installments, tuple):
            raise TypeError("Installments must be provided as a tuple.")

        if len(self.installments) != self.tenure_months:
            raise ValueError(
                "Number of installments must match loan tenure."
            )

        for installment in self.installments:
            if not isinstance(installment, RepaymentInstallment):
                raise TypeError(
                    "Each item must be a RepaymentInstallment instance."
                )

        self._validate_installment_sequence()

    def _validate_installment_sequence(self) -> None:
        """Validate installment numbering, dates, and balance continuity."""

        previous_installment = None

        for expected_number, installment in enumerate(
            self.installments, start=1
        ):

            # 1. if current intallment record number is not equal with the expected number(sequence start from 1), then

            if installment.installment_number != expected_number:
                raise ValueError(
                    "Installment numbers must be sequential."
                )

            #2. only for first intallment record
            if previous_installment is None:
                # 2.1 if opening balance is not equal to original approved loan amount, then
                if installment.opening_balance != self.loan_amount:
                    raise ValueError(
                        "First installment opening balance must "
                        "equal the original loan amount."
                    )
            # 3. for remaining installment records, make sure to assign the current installment record to previous_installment variable
            else:
                # 3.1 if current installment record due date is less than or equal to previous record due date, then
                if installment.due_date <= previous_installment.due_date:
                    raise ValueError(
                        "Installment due dates must be chronological."
                    )

                # 3.2 if current installment record opening balance is not equal to previous record closing balance, then

                if (
                    installment.opening_balance
                    != previous_installment.closing_balance
                ):
                    raise ValueError(
                        "Opening balance must match the previous "
                        "installment's closing balance."
                    )

            previous_installment = installment

        # 4. if total principal repayment amount is not equal to approved loan amount, then
        if self.total_principal_repaid != self.loan_amount:
            raise ValueError(
                "Total principal repaid must equal the original loan amount."
            )

        """
        the above conditions that we are checking , 
        all together will provide us a mathmatical guarranty that closing balance will be zero at the last intallment record.

        however, the below check is optional. 
        it provides another layer of confirmation regarding final closing balance will be exactly zero

        """

        if self.installments[-1].closing_balance != Decimal("0.00"):
            raise ValueError(
                "Final installment closing balance must be zero."
            )

    @property
    def total_principal_repaid(self) -> Decimal:
        """Return the total principal repaid across all installments."""

        return sum(
            (item.principal_component for item in self.installments),
            Decimal("0.00"),
        )

    @property
    def total_interest_payable(self) -> Decimal:
        """Return the total interest payable across all installments."""

        return sum(
            (item.interest_component for item in self.installments),
            Decimal("0.00"),
        )

    @property
    def total_repayment_amount(self) -> Decimal:
        """Return the total amount payable across all installments."""

        return sum(
            (item.installment_amount for item in self.installments),
            Decimal("0.00"),
        )

    @property
    def total_installments(self) -> int:
        """Return the total number of installments."""

        return len(self.installments)
