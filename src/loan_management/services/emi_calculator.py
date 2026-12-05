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

    _validate_emi_inputs(principal, annual_interest_rate, tenure_months)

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



def _validate_emi_inputs(
    principal: Decimal,
    annual_interest_rate: Decimal,
    tenure_months: int,
) -> None:
    """
    Validate the inputs required for EMI calculation.

    Args:
        principal: Loan principal amount.
        annual_interest_rate: Annual interest rate expressed as a percentage.
        tenure_months: Loan repayment tenure in months.

    Raises:
        TypeError: If any input has an incorrect data type.
        ValueError: If any input contains an invalid value.
    """

    # Validate input data types.
    if not isinstance(principal, Decimal):
        raise TypeError("Principal must be a Decimal value.")

    if not isinstance(annual_interest_rate, Decimal):
        raise TypeError("Annual interest rate must be a Decimal value.")

    # bool is a subclass of int in Python, so explicitly reject it.
    if isinstance(tenure_months, bool) or not isinstance(tenure_months, int):
        raise TypeError("Tenure must be an integer.")

    # Validate principal amount.
    if not principal.is_finite():
        raise ValueError("Principal must be a finite value.")

    if principal <= Decimal("0"):
        raise ValueError("Principal must be greater than zero.")

    # Validate annual interest rate.
    if not annual_interest_rate.is_finite():
        raise ValueError("Annual interest rate must be a finite value.")

    if annual_interest_rate < Decimal("0"):
        raise ValueError("Annual interest rate cannot be negative.")

    # Validate loan tenure.
    if tenure_months <= 0:
        raise ValueError("Tenure must be greater than zero.")
