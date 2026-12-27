# FreightAudit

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
