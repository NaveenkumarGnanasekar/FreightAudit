from fastapi import FastAPI
from pydantic import BaseModel
from app.audit.engine import audit

app = FastAPI(title="FreightAudit")
seen: set = set()  # demo only: replace with a database lookup

class AuditRequest(BaseModel):
    bill: dict
    contract: dict
    proof: dict

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/api/v1/audit")
def run_audit(r: AuditRequest):
    return audit(r.bill, r.contract, r.proof, seen)
