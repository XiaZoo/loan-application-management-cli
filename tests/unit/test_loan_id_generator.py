from loan_management.utils import generate_loan_application_id


def test_generate_loan_application_id():
    """Verify that the generated loan application ID has the expected format."""

    loan_application_id = generate_loan_application_id()

    assert loan_application_id.startswith("LOAN-")
    assert len(loan_application_id) == 17


def test_generate_unique_loan_application_ids():
    """Verify that multiple generated loan application IDs are unique."""

    loan_application_ids = {
        generate_loan_application_id()
        for _ in range(1000)
    }

    assert len(loan_application_ids) == 1000