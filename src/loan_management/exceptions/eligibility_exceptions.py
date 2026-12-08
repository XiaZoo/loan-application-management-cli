
class EligibilityAssessmentError(Exception):
    """
    Base exception for eligibility assessment-related errors.
    """
    pass


class InvalidEligibilityRequestError(
    EligibilityAssessmentError,
    TypeError,
):
    """
    Raised when an eligibility assessment request is malformed
    or contains incorrectly typed data.
    """
    pass


class EligibilityValidationError(
    EligibilityAssessmentError,
    ValueError,
):
    """
    Raised when an eligibility assessment request contains
    invalid input values.
    """
    pass
