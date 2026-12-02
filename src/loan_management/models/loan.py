from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal

from loan_management.enums.loan_status import LoanStatus


@dataclass
class Loan:
    """
    Represents a loan application submitted by a customer.

    Attributes:
        loan_application_id: Unique identifier of the loan application.
        customer_id: Identifier of the customer submitting the application.
        loan_amount: Requested loan principal amount.
        tenure_months: Requested loan tenure in months.
        interest_rate: Annual interest rate applicable to the loan.
        status: Current status of the loan application.
        created_at: Timestamp when the loan application was created.
    """

    loan_application_id: str
    customer_id: str
    loan_amount: Decimal
    tenure_months: int
    interest_rate: Decimal

    status: LoanStatus = LoanStatus.PENDING

    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
