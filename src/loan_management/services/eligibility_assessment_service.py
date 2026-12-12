from datetime import date
from decimal import Decimal

from loan_management.constants.eligibility_rules import (
    MINIMUM_ELIGIBLE_AGE,
    MINIMUM_MONTHLY_INCOME,
    MAXIMUM_FOIR_PERCENTAGE,
)
from loan_management.models import (EligibilityAssessmentRequest, EligibilityRuleResult, EligibilityAssessmentResult)
from loan_management.validators import EligibilityValidator
from loan_management.utils import calculate_foir_percentage
from loan_management.enums import EligibilityStatus


class EligibilityAssessmentService:
    """Evaluate individual business rules for loan eligibility."""

    @staticmethod
    def _calculate_age(date_of_birth: date, as_of_date: date) -> int:
        """
        Calculate a person's age on a given date.

        Args:
            date_of_birth: Customer's date of birth.
            as_of_date: Date on which age is evaluated.

        Returns:
            Customer's age in completed years.
        """
        age = as_of_date.year - date_of_birth.year

        if (as_of_date.month, as_of_date.day) < (
            date_of_birth.month,
            date_of_birth.day,
        ):
            age -= 1

        return age

    def _evaluate_age_rule(
        self,
        request: EligibilityAssessmentRequest,
        as_of_date: date | None = None,
    ) -> EligibilityRuleResult:
        """
        Evaluate whether the customer meets the minimum age requirement.
        """
        evaluation_date = as_of_date or date.today()

        customer_age = self._calculate_age(
            request.customer.date_of_birth,
            evaluation_date,
        )

        passed = customer_age >= MINIMUM_ELIGIBLE_AGE

        reason = None
        if not passed:
            reason = (
                f"Customer age is {customer_age} years. "
                f"Minimum required age is {MINIMUM_ELIGIBLE_AGE} years."
            )

        return EligibilityRuleResult(
            rule_name="Minimum Age",
            passed=passed,
            reason=reason,
        )

    @staticmethod
    def _evaluate_income_rule(
        request: EligibilityAssessmentRequest,
    ) -> EligibilityRuleResult:
        """
        Evaluate whether the customer meets the minimum income requirement.
        """
        passed = request.monthly_income >= MINIMUM_MONTHLY_INCOME

        reason = None
        if not passed:
            reason = (
                f"Monthly income is ₹{request.monthly_income}. "
                f"Minimum required monthly income is "
                f"₹{MINIMUM_MONTHLY_INCOME}."
            )

        return EligibilityRuleResult(
            rule_name="Minimum Monthly Income",
            passed=passed,
            reason=reason,
        )

    @staticmethod
    def _evaluate_foir_rule(
        foir_percentage: Decimal,
    ) -> EligibilityRuleResult:
        """
        Evaluate whether the customer's FOIR is within the permitted limit.
        """
        passed = foir_percentage <= MAXIMUM_FOIR_PERCENTAGE

        reason = None
        if not passed:
            reason = (
                f"Calculated FOIR is {foir_percentage}%. "
                f"Maximum permitted FOIR is "
                f"{MAXIMUM_FOIR_PERCENTAGE}%."
            )

        return EligibilityRuleResult(
            rule_name="Maximum FOIR",
            passed=passed,
            reason=reason,
        )


    def assess_eligibility(
        self,
        request: EligibilityAssessmentRequest,
        as_of_date: date | None = None,
    ) -> EligibilityAssessmentResult:
        """
        Perform a complete loan eligibility assessment.

        Args:
            request: Customer, loan and financial information.
            as_of_date: Optional date for evaluating customer age.

        Returns:
            Consolidated eligibility assessment result.

        Raises:
            InvalidEligibilityRequestError: If request data has invalid types.
            EligibilityValidationError: If request data contains invalid values.
        """

        # Step 1: Validate assessment request
        EligibilityValidator.validate(request)

        # Step 2: Calculate FOIR
        foir_percentage = calculate_foir_percentage(
            monthly_income=request.monthly_income,
            existing_monthly_obligations=request.existing_monthly_obligations,
            proposed_emi=request.proposed_emi,
        )

        # Step 3: Evaluate all individual business rules
        age_result = self._evaluate_age_rule(
            request=request,
            as_of_date=as_of_date,
        )

        income_result = self._evaluate_income_rule(
            request=request,
        )

        foir_result = self._evaluate_foir_rule(
            foir_percentage=foir_percentage,
        )

        rule_results: tuple[EligibilityRuleResult, ...] = (
            age_result,
            income_result,
            foir_result,
        )

        # Step 4: Determine overall eligibility status
        is_eligible = all(result.passed for result in rule_results)

        status = (
            EligibilityStatus.ELIGIBLE
            if is_eligible
            else EligibilityStatus.INELIGIBLE
        )

        # Step 5: Return consolidated assessment result
        return EligibilityAssessmentResult(
            customer_id=request.customer.customer_id,
            loan_application_id=request.loan.loan_application_id,
            status=status,
            foir_percentage=foir_percentage,
            rule_results=rule_results,
        )
