# Loan Application Management System

## Overview

A Python-based command-line application designed to manage customer information, loan applications, and simulate core lending operations.

The project is being developed incrementally, following software engineering practices such as layered architecture, object-oriented programming, separation of concerns, exception handling, logging, and automated testing.

## Objectives

The application aims to provide the following capabilities:

- Customer registration and management
- Loan application management
- EMI calculation
- Loan eligibility assessment
- Repayment schedule generation
- CSV-based repayment analysis

## Technology Stack

- **Language:** Python
- **Programming Paradigm:** Object-Oriented Programming
- **Architecture:** Layered Architecture
- **Data Persistence:** JSON
- **Testing:** Pytest
- **Data Processing:** CSV
- **Version Control:** Git and GitHub

## Implemented Features

### Phase 1 — Project Foundation

- Configured Python project structure using the `src` layout.
- Configured virtual environment and project dependencies.
- Established Git version control.
- Configured pytest for automated testing.
- Implemented application logging.

### Phase 2 — Customer Management

- Implemented Customer model using Python dataclasses.
- Implemented unique customer ID generation.
- Implemented customer information validation.
- Implemented customer registration and retrieval.
- Implemented JSON-based customer persistence.
- Implemented customer repository and service layers.
- Added unit and integration tests.

### Phase 3 — Loan Application Management

- Implemented Loan model using Python dataclasses.
- Implemented unique loan application ID generation.
- Implemented loan application validation.
- Implemented JSON-based loan application persistence.
- Implemented loan repository and service layers.
- Implemented loan application creation and retrieval.
- Implemented customer-loan association.
- Implemented loan application status management.
- Implemented allowed status transition validation.
- Added unit and integration tests.

### Phase 4 — EMI Calculation Engine

- Calculates monthly EMI based on principal, annual interest rate, and loan tenure.
- Supports zero-interest loan calculations.
- Calculates total repayment amount.
- Calculates total interest payable.
- Validates input types and values.
- Uses Python's Decimal module for financial calculations.
- Applies ROUND_HALF_UP rounding to two decimal places.

#### EMI Calculation Formula

The monthly EMI is calculated using the reducing-balance formula:

EMI = [P × r × (1 + r)^n] / [(1 + r)^n - 1]

Where:

- P = Principal loan amount.
- r = Monthly interest rate (annual rate / 1200).
- n = Loan tenure in months.

For zero-interest loans:

EMI = Principal / Tenure


## Phase 5: Loan Eligibility Assessment

- Implemented a rule-based loan eligibility assessment engine
to evaluate whether a customer meets predefined lending
eligibility criteria.
- The assessment evaluates customer age, minimum monthly income,
and Fixed Obligations to Income Ratio (FOIR).

### Configured Business Rules

| Rule | Eligibility Criteria |
|---|---|
| Minimum Age | Customer must be at least 21 years old |
| Minimum Monthly Income | ₹25,000 |
| Maximum FOIR | 50% |

### FOIR Calculation Formula

FOIR (Fixed Obligations to Income Ratio) measures the
customer's existing and proposed monthly loan obligations
against their monthly income.

Formula:

FOIR = ((Existing Monthly Obligations + Proposed EMI)
        / Monthly Income) * 100

### Assessment Workflow

1. Receive customer, loan and financial information.
2. Validate the eligibility assessment request.
3. Calculate the proposed loan's FOIR.
4. Evaluate the minimum age requirement.
5. Evaluate the minimum monthly income requirement.
6. Evaluate the maximum FOIR requirement.
7. Consolidate all rule outcomes.
8. Return the final eligibility assessment result.

### Important Note

Eligibility assessment does not represent final loan approval.

An eligible application only indicates that the customer
meets the configured eligibility criteria. Further
underwriting, verification and approval processes may
still be required.

## Phase 6: Repayment Schedule Generator

The Repayment Schedule Generator generates a complete installment-wise
repayment schedule for a loan using the reducing-balance interest method.

### Key Features

- Calculates monthly EMI using the existing EMI calculator.
- Generates monthly installment due dates.
- Preserves the original due-date day wherever possible.
- Handles month-end dates, leap years and year transitions.
- Calculates installment-wise principal and interest components.
- Tracks opening and closing outstanding balances.
- Adjusts the final installment to clear the remaining principal.
- Calculates total principal, total interest and total repayment.

### Calculation Approach

The repayment schedule follows the reducing-balance method.

Monthly interest rate:

    Annual Interest Rate / 1200

Interest component:

    Opening Outstanding Balance * Monthly Interest Rate

Principal component for regular installments:

    Regular EMI - Interest Component

Closing outstanding balance:

    Opening Balance - Principal Component

For the final installment, the entire remaining principal is repaid,
along with the applicable interest.

All financial calculations use Python Decimal to maintain monetary
precision, with amounts rounded to two decimal places using
ROUND_HALF_UP.



## Architecture

The application follows a layered architecture with clearly defined responsibilities.

| Component | Responsibility |
|---|---|
| CLI Layer | Handles user interaction and application input/output. |
| Service Layer | Coordinates application operations and business rules. |
| Repository Layer | Handles data access and JSON persistence. |
| Models | Defines application entities and their attributes. |
| Validators | Validates application data. |
| Exceptions | Defines custom application exceptions. |
| Enums | Defines fixed application values and statuses. |
| Utils | Provides reusable utility functions. |

For more details, refer to [Architecture Documentation](docs/architecture.md).

## Project Structure

```text
loan-application-management-cli/
│
├── data/
├── reports/
│
├── src/
│   └── loan_management/
│       ├── cli/
│       ├── constants/
│       ├── enums/
│       ├── exceptions/
│       ├── logs/
│       ├── models/
│       ├── repositories/
│       ├── services/
│       ├── utils/
│       ├── validators/
│       └── __init__.py
│
├── tests/
│   ├── integration/
│   ├── unit/
│   └── __init__.py
│
├── .gitignore
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd loan-application-management-cli
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 4. Install the project in editable mode

```bash
python -m pip install -e ".[dev]"
```

## Running Tests

Execute the complete test suite:

```bash
python -m pytest -v
```

Execute unit tests only:

```bash
python -m pytest tests/unit -v
```

Execute integration tests only:

```bash
python -m pytest tests/integration -v
```

## Project Status

**Currently under development.**

- Phase 1: Project Foundation — Completed
- Phase 2: Customer Management — Completed
- Phase 3: Loan Application Management — Completed
- Phase 4: EMI Calculation Engine — Completed
- Phase 5: Eligibility Assessment — Completed
- Phase 6: Repayment Schedule Generator — Completed
- Phase 7: CSV Repayment Analysis — Planned
- Phase 8: Integration and Quality Assurance — Planned
