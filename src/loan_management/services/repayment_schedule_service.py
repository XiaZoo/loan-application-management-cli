from datetime import date
from decimal import Decimal

from loan_management.models import RepaymentSchedule, RepaymentInstallment
from loan_management.services import calculate_emi, RepaymentInstallmentCalculator
from loan_management.utils import generate_monthly_due_dates



class RepaymentScheduleService:
    """
    Generate a complete loan repayment schedule by coordinating
    the EMI calculator, due-date utility, and installment calculator.
    """

    def generate_repayment_schedule(
        self,
        loan_application_id: str,
        loan_amount: Decimal,
        annual_interest_rate: Decimal,
        tenure_months: int,
        first_due_date: date,
    ) -> RepaymentSchedule:
        """
        Generate the complete repayment schedule for a loan.

        Args:
            loan_application_id: Unique loan application identifier.
            loan_amount: Original loan principal amount.
            annual_interest_rate: Annual interest rate in percentage.
            tenure_months: Total repayment tenure in months.
            first_due_date: Due date of the first installment.

        Returns:
            RepaymentSchedule: Complete repayment schedule.

        Raises:
            TypeError: If input types are invalid.
            ValueError: If input values or calculations are invalid.
        """

        # Step 1: Calculate the regular monthly EMI.
        regular_emi = calculate_emi(
            principal=loan_amount,
            annual_interest_rate=annual_interest_rate,
            tenure_months=tenure_months,
        )

        # Step 2: Generate monthly installment due dates.
        due_dates = generate_monthly_due_dates(
            first_due_date=first_due_date,
            number_of_installments=tenure_months,
        )

        # Step 3: Initialize the outstanding balance.
        outstanding_balance = loan_amount

        # Step 4: Calculate each installment.
        installments: list[RepaymentInstallment] = []

        for installment_number, due_date in enumerate(
            due_dates,
            start=1,
        ):
            is_final_installment: bool = (
                installment_number == tenure_months
            )

            installment: RepaymentInstallment = (
                RepaymentInstallmentCalculator.calculate_installment(
                    installment_number=installment_number,
                    due_date=due_date,
                    opening_balance=outstanding_balance,
                    regular_emi=regular_emi,
                    annual_interest_rate=annual_interest_rate,
                    is_final_installment=is_final_installment,
                )
            )

            installments.append(installment)

            # Step 5: Carry forward the closing balance.
            outstanding_balance = installment.closing_balance

        # Step 6: Construct the completed repayment schedule.
        return RepaymentSchedule(
            loan_application_id=loan_application_id,
            loan_amount=loan_amount,
            interest_rate=annual_interest_rate,
            tenure_months=tenure_months,
            regular_emi=regular_emi,
            installments=tuple(installments),
        )
