
class CustomerValidationError(ValueError):
    """Raised when a customer information fails validations"""


class CustomerRepositoryError(Exception):
    """Raised when customer data persistence or retrieval fails."""

class CustomerNotFoundError(Exception):
    """
    Raised when a requested customer does not exist.
    """

    pass