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


def test_generate_repayment_schedule_for_zero_interest_loan():
    service = RepaymentScheduleService()

    schedule = service.generate_repayment_schedule(
        loan_application_id="LOAN-ZERO-001",
        loan_amount=Decimal("1200.00"),
        annual_interest_rate=Decimal("0.00"),
        tenure_months=3,
        first_due_date=date(2027, 10, 31),
    )

    assert schedule.regular_emi == Decimal("400.00")

    assert schedule.total_principal_repaid == Decimal("1200.00")
    assert schedule.total_interest_payable == Decimal("0.00")
    assert schedule.total_repayment_amount == Decimal("1200.00")

    assert [
        item.principal_component
        for item in schedule.installments
    ] == [
        Decimal("400.00"),
        Decimal("400.00"),
        Decimal("400.00"),
    ]

    assert all(
        item.interest_component == Decimal("0.00")
        for item in schedule.installments
    )

    assert schedule.installments[-1].closing_balance == Decimal("0.00")


def test_generate_repayment_schedule_for_single_installment():
    service = RepaymentScheduleService()

    schedule = service.generate_repayment_schedule(
        loan_application_id="LOAN-SINGLE-001",
        loan_amount=Decimal("1500.00"),
        annual_interest_rate=Decimal("12.00"),
        tenure_months=1,
        first_due_date=date(2027, 1, 15),
    )

    assert schedule.total_installments == 1

    installment = schedule.installments[0]

    assert installment.installment_number == 1
    assert installment.opening_balance == Decimal("1500.00")
    assert installment.interest_component == Decimal("15.00")
    assert installment.principal_component == Decimal("1500.00")
    assert installment.installment_amount == Decimal("1515.00")
    assert installment.closing_balance == Decimal("0.00")


def test_repayment_schedule_maintains_financial_consistency():
    service = RepaymentScheduleService()

    schedule = service.generate_repayment_schedule(
        loan_application_id="LOAN-CHECK-001",
        loan_amount=Decimal("25000.00"),
        annual_interest_rate=Decimal("10.50"),
        tenure_months=12,
        first_due_date=date(2027, 1, 15),
    )

    # Total principal repaid must equal the original loan amount.
    assert schedule.total_principal_repaid == schedule.loan_amount

    # Total repayment must equal principal plus interest.
    assert (
        schedule.total_repayment_amount
        == schedule.total_principal_repaid
        + schedule.total_interest_payable
    )

    # Every installment must maintain the balance relationship.
    for index, installment in enumerate(schedule.installments):

        assert (
            installment.closing_balance
            == installment.opening_balance
            - installment.principal_component
        )

        if index < len(schedule.installments) - 1:
            next_installment = schedule.installments[index + 1]

            assert (
                next_installment.opening_balance
                == installment.closing_balance
            )

    # The last installment must close the loan.
    assert schedule.installments[-1].closing_balance == Decimal("0.00")

