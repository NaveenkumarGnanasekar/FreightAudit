import os, uuid
from pathlib import Path
from typing import Literal
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from app.core.auth import require
from app.db.session import get_db
from app.documents.extract import FIELDS, extract
from app.documents.ocr import read_lines
from app.models.tables import Document

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])
UPLOADS = Path(os.getenv("UPLOAD_DIR", "uploads"))
staff = require("admin", "accounts_exec", "accounts_mgr")

def view(d):
    return {"id": d.id, "doc_type": d.doc_type, "filename": d.filename, "status": d.status, "fields": d.fields}

@router.post("", status_code=201)
def upload(doc_type: Literal["bill", "pod", "weight_slip"] = Form(), file: UploadFile = File(),
           db=Depends(get_db), user=Depends(staff)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in {".pdf", ".png", ".jpg", ".jpeg"}:
        raise HTTPException(415, "Upload a PDF, PNG or JPG")
    data = file.file.read(10_000_001)
    if len(data) > 10_000_000:
        raise HTTPException(413, "File is over 10 MB")
    UPLOADS.mkdir(parents=True, exist_ok=True)
    path = UPLOADS / f"{uuid.uuid4().hex}{ext}"
    path.write_bytes(data)
    try:
        fields = extract(doc_type, read_lines(str(path)))  # TODO: move to Celery worker
    except Exception:
        path.unlink()
        raise HTTPException(422, "Could not read this file")
    status = "needs_review" if any(f["needs_review"] for f in fields.values()) else "extracted"
    doc = Document(doc_type=doc_type, filename=file.filename, path=str(path),
                   fields=fields, status=status, uploaded_by=user.id)
    db.add(doc)
    db.commit()
    return view(doc)

@router.put("/{doc_id}")
def verify(doc_id: int, values: dict[str, str | float | None], db=Depends(get_db), _=Depends(staff)):
    doc = db.get(Document, doc_id)
    if not doc:
        raise HTTPException(404, "Not found")
    if set(values) - {n for n, _ in FIELDS[doc.doc_type]}:
        raise HTTPException(422, "Unknown field")
    fields = dict(doc.fields)
    for name, value in values.items():
        fields[name] = {**fields[name], "value": value, "needs_review": False}
    doc.fields = fields
    doc.status = "verified"
    db.commit()
    return view(doc)
