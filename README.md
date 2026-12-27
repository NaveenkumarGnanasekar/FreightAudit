# FreightAudit
<<<<<<< HEAD
Catches overcharges in transport bills.

## Run
    docker compose up --build      # web :5173, API docs :8000/docs
    pip install -r backend/requirements.txt
    make test eval

Dev login: admin@example.com / change-me-123 (change before any deployment).

## Status
Working: rules (rate, weight, detention, extras, duplicate, shortage flag), audit API, login with roles, saved bills, one demo screen, data generator, tests.
To build: database migrations, OCR/LLM extraction, matching, tax check, ML models, review assistant, dispute workflow, portal, integrations.

Evaluation uses synthetic data made to match the rules, so it is a sanity check, not real-world accuracy.
=======

Catch overcharges in transport bills before they are paid.

## Problem
Manufacturers and distributors receive many transport invoices. Each should be
checked against the rate contract, proof of delivery and weight slip. At high
volume, checks get skipped and wrong charges get paid.

## Solution
FreightAudit compares what was billed with what should have been billed, and
flags differences for a person to review. Money is calculated by fixed rules,
not by an AI model.

## Working now
- Rate, weight, detention, extra charge and duplicate checks
- Shortage flag for manual review
- Audit API (FastAPI) and a demo screen (React)
- Synthetic bill generator, evaluation script and unit tests

## Planned
OCR and LLM extraction, document matching, database, login and roles,
dispute workflow, transporter portal, ML models and ERP integration.

## Run
    docker compose up --build
Demo: http://localhost:5173 · API docs: http://localhost:8000/docs

## Note
Evaluation uses synthetic data built to match the rules. It checks that the
code behaves as intended and does not measure real-world accuracy.
>>>>>>> c166077caf9b88c329d011c5823808c8dd8b2865
