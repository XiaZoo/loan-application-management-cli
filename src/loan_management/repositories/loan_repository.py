
import json
from decimal import Decimal, InvalidOperation
from datetime import datetime
from pathlib import Path

from loan_management.enums import LoanStatus
from loan_management.exceptions import LoanRepositoryError
from loan_management.models import Loan


class LoanRepository:
    """
    Handles JSON-based persistence of loan applications.
    """

    def __init__(self, file_path: str | Path | None = None) -> None:
        """
        Initialize the loan repository.

        Args:
            file_path: Optional path to the JSON storage file.
                       Uses the default project data path if omitted.
        """

        if file_path is None:

            project_root = Path(__file__).resolve().parent[3]

            self.file_path = project_root / "data" / "Loans.json"

        else:
            self.file_path = Path(file_path)


    @staticmethod
    def _serialize_loan(loan: Loan) -> dict[str, str]:
        """
        Convert a Loan instance into a JSON-serializable dictionary.

        Args:
            loan: Loan instance to serialize.

        Returns:
            dict: JSON-compatible loan representation.
        """

        return {
            "loan_application_id": loan.loan_application_id,
            "customer_id": loan.customer_id,
            "loan_amount": str(loan.loan_amount),
            "tenure_months": loan.tenure_months,
            "interest_rate": str(loan.interest_rate),
            "status": loan.status.value,
            "created_at": loan.created_at.isoformat(),
        }

    @staticmethod
    def _deserialize_loan(data: dict[str, str]) -> Loan:
        """
        Convert a dictionary into a Loan instance.

        Args:
            data: Dictionary containing loan application data.

        Returns:
            Loan: Reconstructed Loan instance.
        """

        return Loan(
            loan_application_id=data["loan_application_id"],
            customer_id=data["customer_id"],
            loan_amount=Decimal(str(data["loan_amount"])),
            tenure_months=data["tenure_months"],
            interest_rate=Decimal(str(data["interest_rate"])),
            status=LoanStatus(data["status"]),
            created_at=datetime.fromisoformat(data["created_at"]),
        )

    def _read_loans(self) -> list[Loan]:
        """
        Read and deserialize all loan applications from JSON storage.

        Returns:
            list[Loan]: Existing loan applications, or an empty list
                        when the storage file does not exist.

        Raises:
            LoanRepositoryError: If the file contains invalid data
                                 or cannot be read.
        """

        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

        except FileNotFoundError:
            return []

        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
            raise LoanRepositoryError(
                "Unable to read loan application data."
            ) from error

        if not isinstance(data, list):
            raise LoanRepositoryError(
                "Invalid loan data format: expected a JSON array."
            )

        loans = []

        for record in data:
            if not isinstance(record, dict):
                raise LoanRepositoryError(
                    "Invalid loan data format: each record must be an object."
                )

            try:
                loan = self._deserialize_loan(record)

            except (
                KeyError,
                TypeError,
                ValueError,
                InvalidOperation,
                OverflowError,
            ) as error:
                raise LoanRepositoryError(
                    "Unable to deserialize loan application data."
                ) from error

            loans.append(loan)

        return loans

    def _write_loans(self, loans: list[Loan]) -> None:
        """
        Serialize and persist loan applications to JSON storage.

        Args:
            loans: Loan applications to persist.

        Raises:
            LoanRepositoryError: If the data cannot be serialized or written.
        """

        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)

            data = [
                self._serialize_loan(loan)
                for loan in loans
            ]

            with open(self.file_path, "w", encoding="utf-8") as file:
                json.dump(
                    data,
                    file,
                    indent=4,
                    ensure_ascii=False,
                )

        except (OSError, TypeError, ValueError) as error:
            raise LoanRepositoryError(
                "Unable to save loan application data."
            ) from error

    def add_loan(self, loan: Loan) -> None:
        """
        Add a loan application to persistent storage.

        Args:
            loan: Loan application to save.

        Raises:
            LoanRepositoryError: If a duplicate ID exists or persistence fails.
        """

        loans = self._read_loans()

        if any(
            existing.loan_application_id == loan.loan_application_id
            for existing in loans
        ):
            raise LoanRepositoryError(
                f"Loan application ID '{loan.loan_application_id}' already exists."
            )

        loans.append(loan)
        self._write_loans(loans)

    def get_loan_by_id(self, loan_application_id: str) -> Loan | None:
        """
        Retrieve a loan application using its unique ID.

        Args:
            loan_application_id: Unique loan application identifier.

        Returns:
            Loan | None: Matching loan, or None if not found.
        """

        loans = self._read_loans()

        for loan in loans:
            if loan.loan_application_id == loan_application_id:
                return loan

        return None

    def get_loans_by_customer_id(self, customer_id: str) -> list[Loan]:
        """
        Retrieve all loan applications belonging to a customer.

        Args:
            customer_id: Unique customer identifier.

        Returns:
            list[Loan]: Loan applications associated with the customer.
        """

        loans = self._read_loans()

        return [
            loan
            for loan in loans
            if loan.customer_id == customer_id
        ]

    def get_all_loans(self) -> list[Loan]:
        """
        Retrieve all persisted loan applications.

        Returns:
            list[Loan]: All stored loan applications.
        """

        return self._read_loans()


    
    def update_loan(self, loan: Loan) -> None:
        """
        Update an existing loan application in persistent storage.

        Args:
            loan: Updated loan application to persist.

        Raises:
            LoanRepositoryError: If the loan application does not exist
                                or persistence fails.
        """

        loans = self._read_loans()

        for index, existing_loan in enumerate(loans):

            if existing_loan.loan_application_id == loan.loan_application_id:
                loans[index] = loan
                self._write_loans(loans)
                return

        raise LoanRepositoryError(
            f"Loan application ID '{loan.loan_application_id}' does not exist."
        )

