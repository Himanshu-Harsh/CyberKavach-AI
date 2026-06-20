from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_officer
from app.models import Case, FIRDraft, Officer
from app.schemas import FIRGenerate
from app.services.fir import generate_fir

router = APIRouter(prefix="/api/fir", tags=["fir"])


@router.post("/generate")
def generate(payload: FIRGenerate, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> dict:
    case = db.get(Case, payload.case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    draft = generate_fir(db, case=case, forensic_job_ids=payload.forensic_job_ids, generated_by=officer.officer_id)
    db.commit()
    return {"draft_id": draft.draft_id, "sha256_hash": draft.sha256_hash, "storage_path": draft.storage_path}


@router.get("/{draft_id}")
def download(draft_id: str, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> FileResponse:
    draft = db.get(FIRDraft, draft_id)
    if not draft:
        raise HTTPException(status_code=404, detail="FIR draft not found")
    return FileResponse(draft.storage_path, filename=f"{draft.draft_id}.docx")
