
from datetime import date
from decimal import Decimal

import pytest

from loan_management.models import RepaymentInstallment
from loan_management.validators import RepaymentInstallmentValidator


def test_validate_calculation_inputs_success():
    """Test valid calculation inputs."""

    result = RepaymentInstallmentValidator.validate_calculation_inputs(
        installment_number=1,
        due_date=date(2027, 1, 15),
        opening_balance=Decimal("1000.00"),
        regular_emi=Decimal("250.00"),
        annual_interest_rate=Decimal("12.00"),
        is_final_installment=False,
    )

    assert result is None


def test_validate_installment_number_type():
    """Test installment number type validation."""

    with pytest.raises(TypeError, match="must be an integer"):
        RepaymentInstallmentValidator.validate_calculation_inputs(
            installment_number=1.5,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("1000.00"),
            regular_emi=Decimal("250.00"),
            annual_interest_rate=Decimal("12.00"),
            is_final_installment=False,
        )


def test_validate_negative_interest_rate():
    """Test negative interest rate validation."""

    with pytest.raises(ValueError, match="cannot be negative"):
        RepaymentInstallmentValidator.validate_calculation_inputs(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("1000.00"),
            regular_emi=Decimal("250.00"),
            annual_interest_rate=Decimal("-12.00"),
            is_final_installment=False,
        )


def test_validate_invalid_opening_balance():
    """Test opening balance validation."""

    with pytest.raises(ValueError, match="must be positive"):
        RepaymentInstallmentValidator.validate_calculation_inputs(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("0.00"),
            regular_emi=Decimal("250.00"),
            annual_interest_rate=Decimal("12.00"),
            is_final_installment=False,
        )


def test_validate_final_installment_flag_type():
    """Test final installment flag type validation."""

    with pytest.raises(TypeError, match="must be a boolean"):
        RepaymentInstallmentValidator.validate_calculation_inputs(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=Decimal("1000.00"),
            regular_emi=Decimal("250.00"),
            annual_interest_rate=Decimal("12.00"),
            is_final_installment=1,
        )


def test_validate_non_decimal_opening_balance():
    """Test opening balance type validation."""

    with pytest.raises(TypeError, match="Decimal"):
        RepaymentInstallmentValidator.validate_calculation_inputs(
            installment_number=1,
            due_date=date(2027, 1, 15),
            opening_balance=1000.00,
            regular_emi=Decimal("250.00"),
            annual_interest_rate=Decimal("12.00"),
            is_final_installment=False,
        )


def test_validate_installment_object():
    """Test valid installment object validation."""

    installment = RepaymentInstallment(
        installment_number=1,
        due_date=date(2027, 1, 15),
        opening_balance=Decimal("1000.00"),
        installment_amount=Decimal("250.00"),
        interest_component=Decimal("10.00"),
        principal_component=Decimal("240.00"),
        closing_balance=Decimal("760.00"),
    )

    RepaymentInstallmentValidator.validate(installment)


def test_validate_invalid_installment_object():
    """Test invalid object type validation."""

    with pytest.raises(TypeError, match="RepaymentInstallment"):
        RepaymentInstallmentValidator.validate("invalid")
