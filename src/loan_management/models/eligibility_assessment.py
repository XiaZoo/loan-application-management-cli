from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal

from loan_management.models import (Customer, Loan)
from loan_management.enums import EligibilityStatus


@dataclass(frozen=True)
class EligibilityAssessmentRequest:
    """
    Represent the information required to perform a loan eligibility assessment.

    Attributes:
        customer: Customer associated with the loan application.
        loan: Loan application being assessed.
        monthly_income: Applicant's monthly income.
        existing_monthly_obligations: Applicant's existing monthly financial obligations.
        proposed_emi: Monthly EMI calculated for the proposed loan.
    """

    customer: Customer
    loan: Loan
    monthly_income: Decimal
    existing_monthly_obligations: Decimal
    proposed_emi: Decimal


@dataclass(frozen=True)
class EligibilityRuleResult:
    """
    Represent the evaluation outcome of an individual eligibility rule.

    Attributes:
        rule_name: Name of the evaluated business rule.
        passed: Indicates whether the business rule was satisfied.
        reason: Explanation of the failure, if applicable.
    """

    rule_name: str
    passed: bool
    reason: str | None = None


@dataclass(frozen=True)
class EligibilityAssessmentResult:
    """
    Represent the consolidated outcome of a loan eligibility assessment.

    Attributes:
        customer_id: Identifier of the assessed customer.
        loan_application_id: Identifier of the assessed loan application.
        is_eligible: Indicates whether the applicant satisfies all eligibility rules.
        foir_percentage: Calculated FOIR percentage, if available.
        rule_results: Outcomes of all evaluated eligibility rules.
        assessed_at: Timestamp when the assessment was performed.
    """

    customer_id: str
    loan_application_id: str
    status: EligibilityStatus
    foir_percentage: Decimal | None
    rule_results: tuple[EligibilityRuleResult, ...]
    assessed_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @property
    def is_eligible(self) -> bool:
        """Return whether the customer meets all eligibility rules."""
        return self.status == EligibilityStatus.ELIGIBLE

    @property
    def rejection_reasons(self) -> tuple[str, ...]:
        """
        Return the failure reasons from all unsuccessful eligibility rules.
        """

        return tuple(
            result.reason
            for result in self.rule_results
            if not result.passed and result.reason is not None
        )
