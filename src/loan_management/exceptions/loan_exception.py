class LoanValidationError(Exception):
    """
    Raised when a loan application fails business validation.
    """

    pass

class LoanRepositoryError(Exception):
    """
    Raised when a loan repository operation fails.
    """

    pass

class LoanNotFoundError(Exception):

    """Raises when a loan record does not exist"""
    pass

class InvalidLoanStatusTransitionError(Exception):

    """Raises when the requested status will violate application lifecycle rule"""

    pass