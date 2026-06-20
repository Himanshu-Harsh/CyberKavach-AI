from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_officer
from app.models import EvidenceFile, Officer
from app.schemas import EvidenceOut
from app.services.evidence import upload_evidence

router = APIRouter(prefix="/api/evidence", tags=["evidence"])


@router.post("/upload", response_model=EvidenceOut)
async def upload(
    case_id: str = Form(...),
    client_sha256: str = Form(...),
    parent_evidence_id: str | None = Form(default=None),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    officer: Officer = Depends(current_officer),
) -> EvidenceFile:
    evidence = await upload_evidence(
        db,
        case_id=case_id,
        upload=file,
        client_sha256=client_sha256,
        officer_id=officer.officer_id,
        parent_evidence_id=parent_evidence_id,
    )
    db.commit()
    db.refresh(evidence)
    return evidence


@router.get("/{case_id}", response_model=list[EvidenceOut])
def list_evidence(case_id: str, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> list[EvidenceFile]:
    return list(db.scalars(select(EvidenceFile).where(EvidenceFile.case_id == case_id).order_by(EvidenceFile.uploaded_at.desc())).all())
