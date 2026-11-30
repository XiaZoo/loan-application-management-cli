import json
import pytest

from loan_management.enums.loan_status import LoanStatus


def test_loan_status_contains_expected_members():
    """Verify that all supported loan statuses are defined."""

    assert set(LoanStatus.__members__) == {
        "PENDING",
        "APPROVED",
        "REJECTED",
    }


@pytest.mark.parametrize(
    ("status", "expected_value"),
    [
        (LoanStatus.PENDING, "PENDING"),
        (LoanStatus.APPROVED, "APPROVED"),
        (LoanStatus.REJECTED, "REJECTED"),
    ],
)
def test_loan_status_values(status, expected_value):
    """Verify that each enum member has the expected string value."""

    assert status.value == expected_value


def test_loan_status_is_string_compatible():
    """Verify that LoanStatus members are string-compatible."""

    assert isinstance(LoanStatus.PENDING, str)


def test_loan_status_json_serialization():
    """Verify that loan statuses can be serialized into JSON."""

    payload = {"status": LoanStatus.PENDING}

    serialized_data = json.dumps(payload)

    assert serialized_data == '{"status": "PENDING"}'


def test_invalid_loan_status_raises_value_error():
    """Verify that unsupported status values are rejected."""

    with pytest.raises(ValueError):
        LoanStatus("INVALID")
