from decimal import Decimal


# Minimum age required for loan eligibility.
MINIMUM_ELIGIBLE_AGE: int = 21

# Minimum monthly income required for loan eligibility.
MINIMUM_MONTHLY_INCOME: Decimal = Decimal("25000.00")

# Maximum permitted Fixed Obligations to Income Ratio.
MAXIMUM_FOIR_PERCENTAGE: Decimal = Decimal("50.00")
