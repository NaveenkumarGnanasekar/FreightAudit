from datetime import datetime
from sqlalchemy import select
from app.models.tables import Contract, Document

class MatchError(Exception):
    pass

def key(v) -> str:
    return str(v or "").strip().upper()

def values(doc) -> dict:
    pending = [n for n, f in doc.fields.items() if f["needs_review"]]
    if pending:
        raise MatchError(f"Document #{doc.id}: confirm these fields first: {', '.join(pending)}")
    return {n: f["value"] for n, f in doc.fields.items() if f["value"] not in (None, "")}

def latest(db, doc_type: str, lr: str):
    for d in db.scalars(select(Document).where(Document.doc_type == doc_type).order_by(Document.id.desc())):
        if key(d.fields.get("lr_no", {}).get("value")) == lr:
            return d
    raise MatchError(f"No {doc_type.replace('_', ' ')} uploaded for LR {lr}")

def find_contract(db, vendor: str, trip_date: str):
    try:
        day = datetime.strptime(str(trip_date).replace("/", "-"), "%d-%m-%Y").date().isoformat()
    except ValueError:
        raise MatchError("Trip date must be DD-MM-YYYY")
    found = [c for c in db.scalars(select(Contract))
             if key(c.vendor) == key(vendor) and c.valid_from <= day <= c.valid_to]
    if len(found) != 1:
        raise MatchError(f"Expected one contract for {vendor} on {day}, found {len(found)}")
    return found[0]
