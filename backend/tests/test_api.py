from fastapi.testclient import TestClient
from app.main import app

BODY = {"bill": {"vendor": "V1", "lr_no": "LR1", "rate_per_t": 2400, "weight_t": 10, "total": 24000},
        "contract": {"rate_per_t": 2400}, "proof": {"weight_t": 10}}

def login(c, email, pw):
    r = c.post("/api/v1/login", data={"username": email, "password": pw})
    return {"Authorization": "Bearer " + r.json()["access_token"]}

def test_login_roles_and_saved_duplicates():
    with TestClient(app) as c:
        assert c.post("/api/v1/audit", json=BODY).status_code == 401
        admin = login(c, "admin@test.in", "test-pass-123")
        assert c.post("/api/v1/audit", json=BODY, headers=admin).json()["status"] == "pass"
        again = c.post("/api/v1/audit", json=BODY, headers=admin).json()
        assert again["findings"][0]["rule"] == "duplicate"
        c.post("/api/v1/users", headers=admin, json={"email": "a@test.in", "password": "audit-pass-1", "role": "auditor"})
        auditor = login(c, "a@test.in", "audit-pass-1")
        assert c.post("/api/v1/audit", json=BODY, headers=auditor).status_code == 403
        assert len(c.get("/api/v1/bills", headers=auditor).json()) == 2
