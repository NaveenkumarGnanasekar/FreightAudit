# FreightAudit

**Catch overcharges in transport bills before you pay them.**

![FreightAudit home page](docs/images/home.png)

## The problem

Manufacturers and distributors receive many transport invoices. Each should be checked against the rate contract, proof of delivery (POD) and weight slip. When volumes are high, checks get skipped and wrong charges get paid.

## The solution

FreightAudit reads the three documents, matches them by LR number, finds the contract for the trip date and recalculates the charges. Flagged bills go to a person, who approves or disputes them. Money is calculated by fixed rules, not by an AI model.

## Screenshots

### Upload and verify
![Document upload](docs/images/upload.png)

### Audit
![Audit result](docs/images/audit.png)

### Exception review
![Exception queue and evidence](docs/images/exceptions.png)

### Overview
![Savings dashboard](docs/images/overview.png)

## Architecture

```mermaid
flowchart TD
    U[Accounts team] --> W[React web app]
    W --> A[FastAPI: login and roles]
    A --> O[Image cleanup and Tesseract OCR]
    O --> V[Field extraction and human check]
    V --> M[Match bill, POD, weight slip, contract]
    M --> R[Audit rules]
    R --> Q[Exception review and disputes]
    Q --> D[(PostgreSQL)]
    D --> B[Dashboard and Isolation Forest]
```

The [target architecture](docs/architecture.png) also includes parts that are **not built yet**.

## Features

- Checks for rate, weight, detention, extra charges and duplicate bills, plus a shortage flag
- Roles: admin, accounts executive, accounts manager, auditor
- Exception queue, dispute tracking, transporter scorecard and CSV export
- Advisory unusual-bill detection (needs 20 audited bills)

## Tech stack

React, Vite, FastAPI, SQLAlchemy, PostgreSQL, Tesseract, Pillow, scikit-learn, Docker Compose

## Run it

```bash
docker compose up --build
```

- Web app: http://localhost:5173
- API docs: http://localhost:8000/docs
- Development login: `admin@example.com` / `change-me-123`

The login and secret key in `docker-compose.yml` are for development only.

### Try the sample

1. Upload the three files in `data/samples/`, choosing the matching document type.
2. Under **Audit**, save a contract: Sri Ganesh Roadways, 1 April 2026 to 31 March 2027, ₹2,400 per tonne, 6 free hours, ₹200 detention per hour.
3. Run the audit with the bill's document number. The expected overcharge is ₹10,120.

## Evaluation

24 generated document sets per scan type, after image cleanup:

| Scan type | Fields correct | Sets sent to a person |
|---|---|---|
| Clean | 99.7% | 2 |
| Tilted | 99.3% | 5 |
| Blurred | 97.6% | 10 |
| Low resolution | 99.7% | 1 |
| Noisy | 35.8% | 24 |

Among automatic decisions there were no missed overcharges or false alarms. These are computer-generated documents with simple layouts, so real scans will likely do worse.

## Tests

```bash
docker compose run --rm --no-deps backend pytest
```

## Limitations and planned work

- Reads `Label: value` layouts only, not tables or handwriting
- Noisy scans are not usable
- No GST check, database migrations or background processing yet
- Planned: review assistant, transporter portal and ERP, GPS and FASTag integrations
