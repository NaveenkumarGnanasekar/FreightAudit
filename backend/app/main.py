<<<<<<< HEAD
import os
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from app.api.v1 import dashboard, documents, matching, review
from app.audit.engine import audit
from app.core.auth import require
from app.core.security import hash_password, make_token, verify_password
from app.db.session import Base, Session, engine, get_db
from app.models.tables import Bill, User
from app.schemas.requests import AuditRequest, NewUser

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)  # TODO: replace with Alembic migrations
    email, pw = os.getenv("ADMIN_EMAIL"), os.getenv("ADMIN_PASSWORD")
    with Session() as db:
        if email and pw and not db.scalar(select(User).where(User.email == email)):
            db.add(User(email=email, password_hash=hash_password(pw), role="admin"))
            db.commit()
    yield

app = FastAPI(title="FreightAudit", lifespan=lifespan)
app.include_router(documents.router)
app.include_router(matching.router)
app.include_router(review.router)
app.include_router(dashboard.router)
=======
from fastapi import FastAPI
from pydantic import BaseModel
from app.audit.engine import audit

app = FastAPI(title="FreightAudit")
seen: set = set()  # demo only: replace with a database lookup

class AuditRequest(BaseModel):
    bill: dict
    contract: dict
    proof: dict
>>>>>>> c166077caf9b88c329d011c5823808c8dd8b2865

@app.get("/health")
def health():
    return {"ok": True}

<<<<<<< HEAD
@app.post("/api/v1/login")
def login(form: OAuth2PasswordRequestForm = Depends(), db=Depends(get_db)):
    user = db.scalar(select(User).where(User.email == form.username))
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return {"access_token": make_token(user.email), "token_type": "bearer"}

@app.post("/api/v1/users", status_code=201)
def add_user(new: NewUser, db=Depends(get_db), _=Depends(require("admin"))):
    if db.scalar(select(User).where(User.email == new.email)):
        raise HTTPException(409, "User exists")
    db.add(User(email=new.email, password_hash=hash_password(new.password), role=new.role))
    db.commit()
    return {"email": new.email, "role": new.role}

@app.post("/api/v1/audit")
def run_audit(r: AuditRequest, db=Depends(get_db),
              user=Depends(require("admin", "accounts_exec", "accounts_mgr"))):
    lr = r.bill.lr_no.strip().upper()
    old = db.scalar(select(Bill.id).where(Bill.vendor == r.bill.vendor, Bill.lr_no == lr).limit(1))
    seen = {(r.bill.vendor, lr)} if old else set()
    result = audit(r.bill.model_dump(), r.contract.model_dump(), r.proof.model_dump(), seen)
    row = Bill(vendor=r.bill.vendor, lr_no=lr, data=r.model_dump(), created_by=user.id, **result)
    db.add(row)
    db.commit()
    return {"id": row.id, **result}

@app.get("/api/v1/bills")
def list_bills(db=Depends(get_db),
               _=Depends(require("admin", "accounts_exec", "accounts_mgr", "auditor"))):
    rows = db.scalars(select(Bill).order_by(Bill.id.desc()).limit(100))
    return [{"id": b.id, "vendor": b.vendor, "lr_no": b.lr_no, "status": b.status, "findings": b.findings} for b in rows]
=======
@app.post("/api/v1/audit")
def run_audit(r: AuditRequest):
    return audit(r.bill, r.contract, r.proof, seen)
>>>>>>> c166077caf9b88c329d011c5823808c8dd8b2865
