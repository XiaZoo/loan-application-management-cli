# System Architecture

## 1. Overview

The Loan Application Management System follows a layered architecture.

The primary objective of this architecture is to separate application responsibilities into distinct layers, ensuring separation of concerns, maintainability, reusability, and testability.

Each layer has a clearly defined responsibility and communicates with other layers through well-defined interfaces.

## 2. Architectural Layers

The application consists of the following primary layers:

### 2.1 Presentation Layer — CLI

**Package:** `loan_management/cli/`

Responsibilities:

- Accept input from users.
- Display application information and operation results.
- Interact with the service layer to execute application operations.
- Handle user-facing interaction and input flow.

The presentation layer should not directly access JSON files or implement business rules.

### 2.2 Service Layer — Business Logic

**Package:** `loan_management/services/`

Responsibilities:

- Coordinate application operations.
- Apply business rules and workflow logic.
- Communicate with repositories to retrieve and persist data.
- Coordinate validation and related service operations.
- Handle business-level exceptions.

Examples:

- Customer registration and retrieval.
- Loan application creation.
- Loan application retrieval.
- Loan application status management.
- Customer-loan association.

The service layer acts as the coordinator between the presentation layer and the data access layer.

### 2.3 Data Access Layer — Repositories

**Package:** `loan_management/repositories/`

Responsibilities:

- Handle data persistence and retrieval.
- Perform repository-level CRUD operations.
- Serialize Python objects into JSON-compatible data.
- Deserialize JSON records into Python objects.
- Handle storage-related errors.

Repositories isolate the service layer from the underlying persistence mechanism.

### 2.4 Data Storage

**Directory:** `data/`

Responsibilities:

- Store customer records.
- Store loan application records.
- Maintain application data between executions.

JSON is currently used as the persistence format.

## 3. Supporting Components

In addition to the primary layers, the application contains supporting packages.

| Package | Responsibility |
|---|---|
| `models/` | Defines application entities using Python dataclasses. |
| `validators/` | Contains validation logic for application data. |
| `enums/` | Defines fixed values such as loan application statuses. |
| `exceptions/` | Contains custom exceptions for validation, repository, and business-level errors. |
| `utils/` | Contains reusable utility functions such as ID generators. |
| `logs/` | Provides a location for application log output. |

These components support the primary layers and help keep responsibilities separated.

## 4. Layer Interaction and Dependency Flow

The primary request-processing flow is:

```text
User
  |
  v
CLI / Presentation Layer
  |
  v
Service Layer
  |
  +------> Validators
  |
  +------> Models / Domain Objects
  |
  v
Repository Layer
  |
  v
JSON Data Storage
```

The service layer coordinates the workflow, while repositories handle persistence.

The presentation layer should communicate through services rather than accessing repositories directly.

Supporting components such as models, validators, enums, exceptions, and utilities are used where required by the application.

## 5. Customer Management Workflow

Customer registration follows this general workflow:

1. The user provides customer information through the presentation layer.
2. The service layer receives the customer details.
3. Customer information is validated.
4. A customer ID is generated.
5. The customer model represents the customer information.
6. The repository persists the customer record in JSON format.
7. The result is returned to the presentation layer.

Customer retrieval follows the service-to-repository flow, with the retrieved customer data returned to the caller.

## 6. Loan Application Management Workflow

Loan application creation follows this workflow:

1. The application receives the customer ID and loan details.
2. The loan application service verifies that the customer exists.
3. A unique loan application ID is generated.
4. A Loan model instance is created.
5. Loan application details are validated.
6. The loan repository persists the application in JSON format.
7. The created loan application is returned to the caller.

### Customer-Loan Relationship

A loan application is associated with a customer through `customer_id`.

This relationship allows the application to:

- Retrieve a loan application using its loan application ID.
- Retrieve all loan applications belonging to a customer.
- Maintain the association between customers and their loan applications.

## 7. Loan Application Status Management

Loan applications use the `LoanStatus` enum to represent their current status.

The implemented statuses are:

- `PENDING`
- `APPROVED`
- `REJECTED`

The application enforces the following status transition rules:

```text
             PENDING
             /    \
            v      v
       APPROVED  REJECTED
```

A loan application can transition from `PENDING` to either `APPROVED` or `REJECTED`.

Once a loan reaches `APPROVED` or `REJECTED`, further status transitions are not allowed under the current business rules.

Invalid transitions are handled through a custom exception.

## 8. Validation and Exception Handling

Validation and exception handling are implemented to protect application data and ensure predictable behaviour.

### Validation

The validators are responsible for checking application data before persistence.

Examples include:

- Required customer information.
- Valid customer details.
- Valid loan amount.
- Valid loan tenure.
- Valid interest rate.

### Custom Exceptions

Custom exceptions provide meaningful error handling for different application scenarios.

Examples include:

- `CustomerValidationError`
- `CustomerNotFoundError`
- `CustomerRepositoryError`
- `LoanValidationError`
- `LoanNotFoundError`
- `LoanRepositoryError`
- `InvalidLoanStatusTransitionError`

Exceptions help distinguish validation failures, missing records, invalid business operations, and persistence failures.

## 9. Data Persistence Strategy

The application currently uses JSON files for data persistence.

The repository layer is responsible for:

- Reading JSON records.
- Converting JSON records into Python objects.
- Adding new records.
- Updating existing records.
- Retrieving records.
- Writing updated records back to storage.

This approach keeps persistence logic separate from business operations and makes it easier to replace the storage mechanism in the future.

## 10. Testing Strategy

The application uses pytest for automated testing.

### Unit Testing

Unit tests validate individual components in isolation.

Examples:

- Model behaviour.
- ID generation.
- Validation rules.
- Repository operations.
- Service-layer business logic.
- Loan status transitions.

Mocks are used where appropriate to isolate the component being tested.

### Integration Testing

Integration tests validate interactions between multiple application components.

Examples:

- Customer registration and persistence.
- Loan application creation.
- Customer-loan association.
- Loan application retrieval.
- Loan status updates.
- Persistence across repository and service instances.

Temporary test data directories are used to prevent integration tests from modifying actual application data.

## 11. Design Principles

The application follows these software engineering principles:

- **Separation of Concerns:** Each layer has a clearly defined responsibility.
- **Single Responsibility Principle:** Components focus on specific responsibilities.
- **DRY:** Reusable logic is maintained to avoid unnecessary duplication.
- **Encapsulation:** Internal implementation details are kept within their respective components.
- **Maintainability:** Modular code makes future changes easier.
- **Testability:** Dependencies can be injected and mocked to support isolated testing.

## 12. Future Enhancements

Potential future improvements include:

- EMI calculation engine.
- Loan eligibility assessment.
- Repayment schedule generation.
- CSV-based repayment analysis.
- Database-backed persistence.
- Expanded CLI workflows.
- Additional integration and end-to-end testing.
