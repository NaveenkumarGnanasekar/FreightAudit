from app.audit.engine import audit

C = {"rate_per_t": 2400, "free_hours": 6, "detention_per_hour": 200}
P = {"weight_t": 18.2, "wait_hours": 4}

def bill(**k):
    return {"vendor": "V1", "lr_no": "LR1", "rate_per_t": 2400, "weight_t": 18.2, "total": 43680, **k}

def test_clean_bill_passes():
    assert audit(bill(), C, P, set())["status"] == "pass"

def test_overcharge_adds_up():
    r = audit(bill(rate_per_t=2650, weight_t=20), C, P, set())
    assert sum(f["excess"] for f in r["findings"]) == 9320

def test_duplicate():
    seen = set()
    audit(bill(), C, P, seen)
    assert audit(bill(), C, P, seen)["findings"][0]["rule"] == "duplicate"
