
from enum import Enum


class LoanStatus(str, Enum):
    """
    Represents the possible statuses of a loan application.

    Inheriting from str allows enum values to behave like strings,
    which makes JSON serialization straightforward.
    """

    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
