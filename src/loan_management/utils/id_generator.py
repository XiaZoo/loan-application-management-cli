
import uuid


def generate_customer_id() -> str:

    """Generate a unique identifier for a customer."""
    return f"CUST-{uuid.uuid4().hex[:12].upper()}"


def generate_loan_application_id() -> str:
    """
    Generate a unique loan application ID.

    Returns:
        str: A unique loan application ID with the LOAN- prefix.
    """

    return f"LOAN-{uuid.uuid4().hex[:12].upper()}"
 