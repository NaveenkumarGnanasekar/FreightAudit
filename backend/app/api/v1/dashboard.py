from fastapi import APIRouter, Depends
from sqlalchemy import select
from app.anomaly.model import MIN_BILLS, unusual
from app.core.auth import require
from app.db.session import get_db
from app.models.tables import Bill, Dispute

router = APIRouter(prefix="/api/v1", tags=["dashboard"])

@router.get("/dashboard")
def dashboard(db=Depends(get_db), _=Depends(require("admin", "accounts_exec", "accounts_mgr", "auditor"))):
    bills = list(db.scalars(select(Bill).order_by(Bill.id)))
    disputes = list(db.scalars(select(Dispute)))
    vendors = {}
    for b in bills:
        v = vendors.setdefault(b.vendor, {"vendor": b.vendor, "bills": 0, "flagged": 0, "excess": 0})
        v["bills"] += 1
        v["flagged"] += b.status == "review"
        v["excess"] += sum(f["excess"] for f in b.findings)
    odd = unusual([b.data["bill"] for b in bills])
    return {"bills": len(bills), "flagged": sum(b.status == "review" for b in bills),
            "excess": sum(v["excess"] for v in vendors.values()),
            "claimed": sum(d.claimed for d in disputes), "recovered": sum(d.recovered for d in disputes),
            "vendors": sorted(vendors.values(), key=lambda v: -v["excess"]),
            "anomaly_needs": max(MIN_BILLS - len(bills), 0),
            "unusual": [{"id": bills[i].id, "vendor": bills[i].vendor, "lr_no": bills[i].lr_no} for i in odd]}
