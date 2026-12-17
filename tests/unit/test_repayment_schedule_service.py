from datetime import date
from decimal import Decimal
from unittest.mock import call, patch
import pytest

from loan_management.models import RepaymentInstallment
from loan_management.services import RepaymentScheduleService


@pytest.fixture
def service():
    return RepaymentScheduleService()


@pytest.fixture
def sample_installments():
    first_installment = RepaymentInstallment(
        installment_number=1,
        due_date=date(2027, 1, 31),
        opening_balance=Decimal("1000.00"),
        installment_amount=Decimal("410.00"),
        interest_component=Decimal("10.00"),
        principal_component=Decimal("400.00"),
        closing_balance=Decimal("600.00"),
    )

    second_installment = RepaymentInstallment(
        installment_number=2,
        due_date=date(2027, 2, 28),
        opening_balance=Decimal("600.00"),
        installment_amount=Decimal("606.00"),
        interest_component=Decimal("6.00"),
        principal_component=Decimal("600.00"),
        closing_balance=Decimal("0.00"),
    )

    return first_installment, second_installment


def test_generate_repayment_schedule_successfully(
    service,
    sample_installments,
):
    loan_amount = Decimal("1000.00")
    interest_rate = Decimal("12.00")
    tenure_months = 2
    regular_emi = Decimal("410.00")

    due_dates = (
        date(2027, 1, 31),
        date(2027, 2, 28),
    )

    with (
        patch(
            "loan_management.services.repayment_schedule_service.calculate_emi",
            return_value=regular_emi,
        ) as mock_emi,
        patch(
            "loan_management.services.repayment_schedule_service.generate_monthly_due_dates",
            return_value=due_dates,
        ) as mock_dates,
        patch(
            "loan_management.services.repayment_schedule_service.RepaymentInstallmentCalculator.calculate_installment",
            side_effect=sample_installments,
        ) as mock_installment,
    ):
        result = service.generate_repayment_schedule(
            loan_application_id="LOAN-123",
            loan_amount=loan_amount,
            annual_interest_rate=interest_rate,
            tenure_months=tenure_months,
            first_due_date=date(2027, 1, 31),
        )

    # Verify the EMI calculator was called correctly.
    mock_emi.assert_called_once_with(
        principal=loan_amount,
        annual_interest_rate=interest_rate,
        tenure_months=tenure_months,
    )

    # Verify the due-date utility was called correctly.
    mock_dates.assert_called_once_with(
        first_due_date=date(2027, 1, 31),
        number_of_installments=tenure_months,
    )

    # Verify installment calculation was performed twice.
    assert mock_installment.call_count == 2

    # Verify the returned schedule metadata.
    assert result.loan_application_id == "LOAN-123"
    assert result.loan_amount == loan_amount
    assert result.interest_rate == interest_rate
    assert result.tenure_months == tenure_months
    assert result.regular_emi == regular_emi

    # Verify the generated installments.
    assert result.total_installments == 2
    assert result.installments == sample_installments

    # Verify schedule summary.
    assert result.total_principal_repaid == Decimal("1000.00")
    assert result.total_interest_payable == Decimal("16.00")
    assert result.total_repayment_amount == Decimal("1016.00")


def test_generate_repayment_schedule_carries_forward_balance(
    service,
    sample_installments,
):
    with (
        patch(
            "loan_management.services.repayment_schedule_service.calculate_emi",
            return_value=Decimal("410.00"),
        ),
        patch(
            "loan_management.services.repayment_schedule_service.generate_monthly_due_dates",
            return_value=(
                date(2027, 1, 31),
                date(2027, 2, 28),
            ),
        ),
        patch(
            "loan_management.services.repayment_schedule_service.RepaymentInstallmentCalculator.calculate_installment",
            side_effect=sample_installments,
        ) as mock_installment,
    ):
        service.generate_repayment_schedule(
            loan_application_id="LOAN-123",
            loan_amount=Decimal("1000.00"),
            annual_interest_rate=Decimal("12.00"),
            tenure_months=2,
            first_due_date=date(2027, 1, 31),
        )

    expected_calls = [
        call(
            installment_number=1,
            due_date=date(2027, 1, 31),
            opening_balance=Decimal("1000.00"),
            regular_emi=Decimal("410.00"),
            annual_interest_rate=Decimal("12.00"),
            is_final_installment=False,
        ),
        call(
            installment_number=2,
            due_date=date(2027, 2, 28),
            opening_balance=Decimal("600.00"),
            regular_emi=Decimal("410.00"),
            annual_interest_rate=Decimal("12.00"),
            is_final_installment=True,
        ),
    ]

    assert mock_installment.call_args_list == expected_calls


def test_generate_repayment_schedule_propagates_emi_error(service):
    with patch(
        "loan_management.services.repayment_schedule_service.calculate_emi",
        side_effect=ValueError("Invalid EMI inputs."),
    ):
        with pytest.raises(
            ValueError,
            match="Invalid EMI inputs.",
        ):
            service.generate_repayment_schedule(
                loan_application_id="LOAN-123",
                loan_amount=Decimal("1000.00"),
                annual_interest_rate=Decimal("12.00"),
                tenure_months=2,
                first_due_date=date(2027, 1, 31),
            )
