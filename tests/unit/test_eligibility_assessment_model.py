from decimal import Decimal
import pytest

from loan_management.enums import EligibilityStatus
from loan_management.models import (EligibilityAssessmentResult, EligibilityRuleResult)


@pytest.fixture
def rule_results():
    return (
        EligibilityRuleResult(
            rule_name="Minimum Age",
            passed=True,
        ),
        EligibilityRuleResult(
            rule_name="Minimum Monthly Income",
            passed=False,
            reason="Monthly income is below the minimum requirement.",
        ),
        EligibilityRuleResult(
            rule_name="Maximum FOIR",
            passed=False,
            reason="Calculated FOIR exceeds the permitted limit.",
        ),
    )


@pytest.fixture
def assessment_result(rule_results):
    return EligibilityAssessmentResult(
        customer_id="CUST-123",
        loan_application_id="LOAN-123",
        status=EligibilityStatus.INELIGIBLE,
        foir_percentage=Decimal("55.00"),
        rule_results=rule_results,
    )


def test_assessment_result_contains_identifiers(assessment_result):
    assert assessment_result.customer_id == "CUST-123"
    assert assessment_result.loan_application_id == "LOAN-123"


def test_assessment_result_contains_correct_status(assessment_result):
    assert assessment_result.status == EligibilityStatus.INELIGIBLE
    assert assessment_result.is_eligible is False


def test_assessment_result_contains_all_rule_results(assessment_result):
    assert len(assessment_result.rule_results) == 3


def test_rejection_reasons_include_only_failed_rules(assessment_result):
    assert assessment_result.rejection_reasons == (
        "Monthly income is below the minimum requirement.",
        "Calculated FOIR exceeds the permitted limit.",
    )


def test_passed_rule_does_not_include_rejection_reason():
    result = EligibilityRuleResult(
        rule_name="Minimum Age",
        passed=True,
    )

    assert result.reason is None


def test_failed_rule_can_have_reason():
    result = EligibilityRuleResult(
        rule_name="Maximum FOIR",
        passed=False,
        reason="FOIR exceeds the permitted limit.",
    )

    assert result.passed is False
    assert result.reason is not None


def test_assessment_timestamp_is_timezone_aware(assessment_result):
    assert assessment_result.assessed_at.tzinfo is not None
    assert assessment_result.assessed_at.utcoffset() is not None


def test_assessment_result_is_immutable(assessment_result):
    with pytest.raises(AttributeError):
        assessment_result.status = EligibilityStatus.ELIGIBLE


def test_rule_results_are_stored_as_tuple(assessment_result):
    assert isinstance(assessment_result.rule_results, tuple)
