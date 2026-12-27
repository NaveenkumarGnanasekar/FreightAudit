from fastapi.testclient import TestClient
from app.api.v1 import documents
from app.main import app

DOCS = {"bill": ["Transporter: Sri Ganesh Roadways", "LR No: LR1001", "Weight (t): 20", "Rate per tonne: 2650",
                 "Detention charges: 800", "Total: 53800"],
        "pod": ["LR No: LR1001", "Waiting hours: 3", "Shortage: 0"],
        "weight_slip": ["LR No: LR1001", "Date: 20-12-2026", "Net Weight: 18200 kg"]}

def test_three_documents_to_findings(monkeypatch):
    with TestClient(app) as c:
        token = c.post("/api/v1/login", data={"username": "admin@test.in", "password": "test-pass-123"}).json()["access_token"]
        h = {"Authorization": f"Bearer {token}"}
        ids = {}
        for kind, lines in DOCS.items():
            monkeypatch.setattr(documents, "read_lines", lambda p, l=lines: [(x, 95) for x in l])
            ids[kind] = c.post("/api/v1/documents", headers=h, data={"doc_type": kind}, files={"file": ("a.png", b"x")}).json()["id"]
        url = f"/api/v1/match/{ids['bill']}"
        assert c.post(url, headers=h).status_code == 422  # no contract yet
        contract = {"vendor": "Sri Ganesh Roadways", "valid_from": "2026-04-01",
               "valid_to": "2027-03-31", "terms": {"rate_per_t": 2400, "free_hours": 6, "detention_per_hour": 200}}
        assert c.post("/api/v1/contracts", headers=h, json=contract).status_code == 201
        assert c.post("/api/v1/contracts", headers=h, json=contract).status_code == 409
        assert c.post(url, headers=h).json()["total_excess"] == 10120
        assert c.post(url, headers=h).status_code == 409

        row = next(r for r in c.get("/api/v1/review", headers=h).json() if r["lr_no"] == "LR1001")  # DB is shared across tests
        assert row["excess"] == 10120
        assert len(c.get(f"/api/v1/review/{row['id']}", headers=h).json()["documents"]) == 3
        decision = f"/api/v1/review/{row['id']}/decision"
        body = {"action": "dispute", "note": "Rate and weight wrong"}
        assert c.post(decision, headers=h, json=body).status_code == 200
        assert c.post(decision, headers=h, json=body).status_code == 409
        d = c.get("/api/v1/disputes", headers=h).json()[0]
        assert d["claimed"] == 10120 and d["status"] == "open"
        done = c.post(f"/api/v1/disputes/{d['id']}/close", headers=h, json={"recovered": 9320, "note": "Credit note"})
        assert done.status_code == 200
