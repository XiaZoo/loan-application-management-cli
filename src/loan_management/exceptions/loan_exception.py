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