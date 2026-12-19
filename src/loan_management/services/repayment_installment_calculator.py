
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from loan_management.models import RepaymentInstallment
from loan_management.validators import RepaymentInstallmentValidator


CENT = Decimal("0.01")
MONTHLY_RATE_DIVISOR = Decimal("1200")


class RepaymentInstallmentCalculator:
    """
    Calculate the financial breakdown of an individual loan installment.

    Supports regular installments and final-installment adjustments
    using the reducing balance interest calculation methodology.
    """

    @staticmethod
    def calculate_installment(
        installment_number: int,
        due_date: date,
        opening_balance: Decimal,
        regular_emi: Decimal,
        annual_interest_rate: Decimal,
        is_final_installment: bool = False,
    ) -> RepaymentInstallment:
        """
        Calculate an individual installment's financial components.

        Args:
            installment_number: Sequential installment number.
            due_date: Scheduled installment due date.
            opening_balance: Outstanding principal before the installment.
            regular_emi: Regular monthly EMI calculated by Phase 4.
            annual_interest_rate: Annual interest rate in percentage.
            is_final_installment: Whether this is the final installment.

        Returns:
            RepaymentInstallment: Calculated installment details.

        Raises:
            TypeError: If an argument has an incorrect type.
            ValueError: If an argument or financial calculation is invalid.
        """

        RepaymentInstallmentValidator.validate_calculation_inputs(
            installment_number=installment_number,
            due_date=due_date,
            opening_balance=opening_balance,
            regular_emi=regular_emi,
            annual_interest_rate=annual_interest_rate,
            is_final_installment=is_final_installment,
        )

        monthly_interest_rate = (
            annual_interest_rate / MONTHLY_RATE_DIVISOR
        )

        interest_component = (
            opening_balance * monthly_interest_rate
        ).quantize(CENT, rounding=ROUND_HALF_UP)

        if is_final_installment:
            principal_component = opening_balance.quantize(
                CENT,
                rounding=ROUND_HALF_UP,
            )
        else:
            principal_component = (
                regular_emi - interest_component
            ).quantize(CENT, rounding=ROUND_HALF_UP)

            if principal_component <= Decimal("0.00"):
                raise ValueError(
                    "Principal component must be positive. "
                    "Regular EMI must exceed the interest component."
                )

            if principal_component >= opening_balance:
                raise ValueError(
                    "Regular installment cannot fully repay or exceed "
                    "the outstanding principal. Mark it as the final "
                    "installment if it is intended to close the loan."
                )

        installment_amount = (
            principal_component + interest_component
        ).quantize(CENT, rounding=ROUND_HALF_UP)

        closing_balance = (
            opening_balance - principal_component
        ).quantize(CENT, rounding=ROUND_HALF_UP)

        installment = RepaymentInstallment(
            installment_number=installment_number,
            due_date=due_date,
            opening_balance=opening_balance,
            installment_amount=installment_amount,
            interest_component=interest_component,
            principal_component=principal_component,
            closing_balance=closing_balance,
        )

        RepaymentInstallmentValidator.validate(installment)

        return installment
