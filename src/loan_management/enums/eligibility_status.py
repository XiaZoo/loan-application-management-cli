
from enum import Enum


class EligibilityStatus(str, Enum):
    """
    Represent the possible status outcomes of a loan eligibility assessment.
    """

    PENDING = "PENDING"
    ELIGIBLE = "ELIGIBLE"
    INELIGIBLE = "INELIGIBLE"
