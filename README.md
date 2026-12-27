# FreightAudit
Catches overcharges in transport bills.

## Run
    docker compose up --build      # web :5173, API docs :8000/docs
    pip install -r backend/requirements.txt
    make test eval

## Status
Working: rules (rate, weight, detention, extras, duplicate, shortage flag), audit API, one demo screen, data generator, tests.
To build: login and roles, database, OCR/LLM extraction, matching, tax check, ML models, review assistant, dispute workflow, portal, integrations.

Evaluation uses synthetic data made to match the rules, so it is a sanity check, not real-world accuracy.
