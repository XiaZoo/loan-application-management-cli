from decimal import Decimal, ROUND_HALF_UP


def calculate_emi(
    principal: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
) -> Decimal:
    """
    Calculate the monthly EMI using the reducing-balance method.

    Args:
        principal: The loan principal amount.
        annual_interest_rate: Annual interest rate expressed as a percentage.
        tenure_months: Loan repayment tenure in months.

    Returns:
        Monthly EMI rounded to two decimal places.

    """

    # Convert annual percentage rate into monthly decimal rate.
    monthly_interest_rate = annual_interest_rate / Decimal("1200")

    # Handle zero-interest loans separately.
    if monthly_interest_rate == Decimal("0"):
        emi = principal / Decimal(tenure_months)
    else:
        # Apply the reducing-balance EMI formula.
        rate_factor = (Decimal("1") + monthly_interest_rate) ** tenure_months

        emi = (
            principal
            * monthly_interest_rate
            * rate_factor
        ) / (rate_factor - Decimal("1"))

    # Round the final EMI to two decimal places.
    return emi.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )
