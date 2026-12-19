from datetime import date
from decimal import Decimal

from loan_management.models import RepaymentInstallment


class RepaymentInstallmentValidator:
    """
    Validate repayment installment calculation inputs and results.

    Provides centralized validation for installment-level financial
    calculations and repayment installment domain objects.
    """

    @staticmethod
    def validate_calculation_inputs(
        installment_number: int,
        due_date: date,
        opening_balance: Decimal,
        regular_emi: Decimal,
        annual_interest_rate: Decimal,
        is_final_installment: bool,
    ) -> None:
        """
        Validate inputs required for installment calculation.

        Args:
            installment_number: Sequential installment number.
            due_date: Scheduled installment due date.
            opening_balance: Outstanding principal before installment.
            regular_emi: Regular monthly EMI.
            annual_interest_rate: Annual interest rate in percentage.
            is_final_installment: Whether this is the final installment.

        Raises:
            TypeError: If an argument has an incorrect type.
            ValueError: If an argument contains an invalid value.
        """

        if isinstance(installment_number, bool) or not isinstance(
            installment_number, int
        ):
            raise TypeError("Installment number must be an integer.")

        if installment_number <= 0:
            raise ValueError("Installment number must be positive.")

        if not isinstance(due_date, date):
            raise TypeError("Due date must be a date instance.")

        monetary_inputs = {
            "opening_balance": opening_balance,
            "regular_emi": regular_emi,
            "annual_interest_rate": annual_interest_rate,
        }

        for field_name, value in monetary_inputs.items():
            if not isinstance(value, Decimal):
                raise TypeError(
                    f"{field_name} must be a Decimal instance."
                )

            if not value.is_finite():
                raise ValueError(
                    f"{field_name} must be a finite Decimal value."
                )

        if opening_balance <= Decimal("0.00"):
            raise ValueError("Opening balance must be positive.")

        if regular_emi <= Decimal("0.00"):
            raise ValueError("Regular EMI must be positive.")

        if annual_interest_rate < Decimal("0.00"):
            raise ValueError("Annual interest rate cannot be negative.")

        if not isinstance(is_final_installment, bool):
            raise TypeError(
                "Final installment indicator must be a boolean."
            )

        currency_fields = {
            "opening_balance": opening_balance,
            "regular_emi": regular_emi,
        }

        for field_name, value in currency_fields.items():
            if value != value.quantize(Decimal("0.01")):
                raise ValueError(
                    f"{field_name} must have at most two decimal places."
                )

    @staticmethod
    def validate(installment: RepaymentInstallment) -> None:
        """
        Validate a calculated repayment installment.

        Args:
            installment: Calculated repayment installment.

        Raises:
            TypeError: If the supplied object is not a RepaymentInstallment.
            ValueError: If the installment violates financial rules.
        """

        if not isinstance(installment, RepaymentInstallment):
            raise TypeError(
                "Expected a RepaymentInstallment instance."
            )

        if (
            installment.installment_amount
            != installment.principal_component
            + installment.interest_component
        ):
            raise ValueError(
                "Installment amount does not match its components."
            )

        if (
            installment.opening_balance
            - installment.principal_component
            != installment.closing_balance
        ):
            raise ValueError(
                "Installment closing balance is inconsistent."
            )

        if installment.closing_balance < Decimal("0.00"):
            raise ValueError("Closing balance cannot be negative.")
