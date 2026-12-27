from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
from app.core.auth import require
from app.db.session import get_db
from app.models.tables import Bill, Decision, Dispute, Document

router = APIRouter(prefix="/api/v1", tags=["review"])
viewer = require("admin", "accounts_exec", "accounts_mgr", "auditor")
approver = require("admin", "accounts_mgr")

class DecisionIn(BaseModel):
    action: Literal["approve", "dispute"]
    note: str = Field(min_length=3)

class CloseIn(BaseModel):
    recovered: float = Field(ge=0)
    note: str = Field(min_length=3)

def excess(b):
    return sum(f["excess"] for f in b.findings)

def get(db, model, row_id):
    row = db.get(model, row_id)
    if not row:
        raise HTTPException(404, "Not found")
    return row

@router.get("/review")
def queue(db=Depends(get_db), _=Depends(viewer)):
    done = select(Decision.bill_id)
    rows = db.scalars(select(Bill).where(Bill.status == "review", Bill.id.not_in(done)).order_by(Bill.id))
    return [{"id": b.id, "vendor": b.vendor, "lr_no": b.lr_no, "excess": excess(b)} for b in rows]

@router.get("/review/{bill_id}")
def detail(bill_id: int, db=Depends(get_db), _=Depends(viewer)):
    b = get(db, Bill, bill_id)
    docs = [b.data[k] for k in ("bill_doc_id", "pod_doc_id", "slip_doc_id") if k in b.data]
    return {"id": b.id, "vendor": b.vendor, "lr_no": b.lr_no, "findings": b.findings, "excess": excess(b),
            "billed": b.data["bill"], "contract": b.data["contract"], "proof": b.data["proof"],
            "documents": [{"id": d, "type": get(db, Document, d).doc_type} for d in docs]}

@router.get("/review/file/{doc_id}")
def document_file(doc_id: int, db=Depends(get_db), _=Depends(viewer)):
    return FileResponse(get(db, Document, doc_id).path)

@router.post("/review/{bill_id}/decision")
def decide(bill_id: int, d: DecisionIn, db=Depends(get_db), user=Depends(approver)):
    b = get(db, Bill, bill_id)
    if b.status != "review" or db.scalar(select(Decision).where(Decision.bill_id == b.id)):
        raise HTTPException(409, "This bill is not waiting for a decision")
    db.add(Decision(bill_id=b.id, action=d.action, note=d.note, decided_by=user.id))
    if d.action == "dispute":
        db.add(Dispute(bill_id=b.id, claimed=excess(b), note=d.note))
    db.commit()
    return {"ok": True}

@router.get("/disputes")
def disputes(db=Depends(get_db), _=Depends(viewer)):
    rows = db.execute(select(Dispute, Bill).join(Bill, Bill.id == Dispute.bill_id).order_by(Dispute.id.desc()))
    return [{"id": d.id, "vendor": b.vendor, "lr_no": b.lr_no, "claimed": d.claimed,
             "recovered": d.recovered, "status": d.status, "note": d.note} for d, b in rows]

@router.post("/disputes/{dispute_id}/close")
def close(dispute_id: int, c: CloseIn, db=Depends(get_db), _=Depends(approver)):
    d = get(db, Dispute, dispute_id)
    if d.status != "open":
        raise HTTPException(409, "Already closed")
    d.status, d.recovered, d.note = "closed", c.recovered, f"{d.note} | Closed: {c.note}"
    db.commit()
    return {"ok": True}
