from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ValidationError, model_validator
from sqlalchemy import select
from app.audit.engine import audit
from app.core.auth import require
from app.db.session import get_db
from app.matching.linker import MatchError, find_contract, key, latest, values
from app.models.tables import Bill, Contract, Document
from app.schemas.requests import AuditRequest, ContractIn

router = APIRouter(prefix="/api/v1", tags=["matching"])

class NewContract(BaseModel):
    vendor: str
    valid_from: date
    valid_to: date
    terms: ContractIn

    @model_validator(mode="after")
    def dates_in_order(self):
        if self.valid_to < self.valid_from:
            raise ValueError("valid_to is before valid_from")
        return self

@router.post("/contracts", status_code=201)
def add_contract(c: NewContract, db=Depends(get_db), _=Depends(require("admin", "accounts_mgr"))):
    for old in db.scalars(select(Contract)):
        if (key(old.vendor) == key(c.vendor) and old.valid_from <= c.valid_to.isoformat()
                and c.valid_from.isoformat() <= old.valid_to):
            raise HTTPException(409, f"Contract #{old.id} already covers these dates")
    row = Contract(vendor=c.vendor.strip(), valid_from=c.valid_from.isoformat(),
                   valid_to=c.valid_to.isoformat(), terms=c.terms.model_dump())
    db.add(row)
    db.commit()
    return {"id": row.id}

@router.post("/match/{doc_id}")
def match(doc_id: int, db=Depends(get_db),
          user=Depends(require("admin", "accounts_exec", "accounts_mgr"))):
    doc = db.get(Document, doc_id)
    if not doc or doc.doc_type != "bill":
        raise HTTPException(404, "Bill document not found")
    try:
        bill = values(doc)
        lr = key(bill.get("lr_no"))
        pod, slip = latest(db, "pod", lr), latest(db, "weight_slip", lr)
        proof, weighed = values(pod), values(slip)
        contract = find_contract(db, bill.get("vendor"), weighed.get("trip_date"))
        req = AuditRequest(bill={**bill, "vendor": contract.vendor, "lr_no": lr},
                           contract=contract.terms, proof={**proof, **weighed})
    except MatchError as e:
        raise HTTPException(422, str(e))
    except ValidationError as e:
        raise HTTPException(422, "Missing or invalid: " + ", ".join(str(x["loc"][-1]) for x in e.errors()))
    old = list(db.scalars(select(Bill).where(Bill.vendor == contract.vendor, Bill.lr_no == lr)))
    if any(b.data.get("bill_doc_id") == doc.id for b in old):
        raise HTTPException(409, "This bill document is already audited")
    result = audit(req.bill.model_dump(), req.contract.model_dump(), req.proof.model_dump(),
                   {(contract.vendor, lr)} if old else set())
    data = {**req.model_dump(), "bill_doc_id": doc.id, "pod_doc_id": pod.id,
            "slip_doc_id": slip.id, "contract_id": contract.id}
    row = Bill(vendor=contract.vendor, lr_no=lr, data=data, created_by=user.id, **result)
    db.add(row)
    db.commit()
    return {"id": row.id, "total_excess": sum(f["excess"] for f in result["findings"]), **result}
