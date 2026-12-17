from datetime import date
from decimal import Decimal

from loan_management.services import RepaymentScheduleService


def test_generate_complete_repayment_schedule_with_interest():
    service = RepaymentScheduleService()

    schedule = service.generate_repayment_schedule(
        loan_application_id="LOAN-INT-001",
        loan_amount=Decimal("10000.00"),
        annual_interest_rate=Decimal("12.00"),
        tenure_months=3,
        first_due_date=date(2028, 1, 31),
    )

    # Verify schedule metadata.
    assert schedule.loan_application_id == "LOAN-INT-001"
    assert schedule.loan_amount == Decimal("10000.00")
    assert schedule.interest_rate == Decimal("12.00")
    assert schedule.tenure_months == 3

    # Verify regular EMI.
    assert schedule.regular_emi == Decimal("3400.22")

    # Verify installment count.
    assert len(schedule.installments) == 3

    # Verify due dates, including leap-year handling.
    assert [item.due_date for item in schedule.installments] == [
        date(2028, 1, 31),
        date(2028, 2, 29),
        date(2028, 3, 31),
    ]

    # Verify financial summary.
    assert schedule.total_principal_repaid == Decimal("10000.00")
    assert schedule.total_interest_payable == Decimal("200.67")
    assert schedule.total_repayment_amount == Decimal("10200.67")

    # Verify the final installment closes the loan.
    assert schedule.installments[-1].closing_balance == Decimal("0.00")

    # Verify the final installment adjustment.
    assert (
        schedule.installments[-1].installment_amount
        == Decimal("3400.23")
    )
