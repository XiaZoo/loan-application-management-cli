from decimal import Decimal, ROUND_HALF_UP


def calculate_foir_percentage(
    monthly_income: Decimal,
    existing_monthly_obligations: Decimal,
    proposed_emi: Decimal,
) -> Decimal:
    """
    Calculate the Fixed Obligations to Income Ratio (FOIR).

    Args:
        monthly_income: Applicant's total monthly income.
        existing_monthly_obligations: Applicant's existing monthly
            financial obligations.
        proposed_emi: Proposed loan's monthly EMI.

    Returns:
        FOIR percentage rounded to two decimal places.

    Raises:
        TypeError: If any input is not a Decimal instance.
        ValueError: If income is non-positive or any input is
            negative or non-finite.
    """

    financial_inputs = {
        "monthly_income": monthly_income,
        "existing_monthly_obligations": existing_monthly_obligations,
        "proposed_emi": proposed_emi,
    }

    # Validate input types and values.
    for field_name, value in financial_inputs.items():

        if not isinstance(value, Decimal):
            raise TypeError(
                f"{field_name} must be a Decimal instance."
            )

        if not value.is_finite():
            raise ValueError(
                f"{field_name} must be a finite number."
            )

        if value < Decimal("0"):
            raise ValueError(
                f"{field_name} cannot be negative."
            )

    if monthly_income == Decimal("0"):
        raise ValueError("Monthly income must be greater than zero.")

    # Calculate FOIR percentage.
    total_monthly_obligations = (
        existing_monthly_obligations + proposed_emi
    )

    foir_percentage = (
        total_monthly_obligations / monthly_income
    ) * Decimal("100")

    return foir_percentage.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )
