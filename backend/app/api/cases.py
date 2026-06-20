from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.core.security import can_access_case, current_officer
from app.models import Case, Officer
from app.schemas import CaseCreate, CaseOut, Webhook1930
from app.services.cases import create_case

router = APIRouter(prefix="/api/cases", tags=["cases"])


@router.post("", response_model=CaseOut)
def create(payload: CaseCreate, request: Request, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> Case:
    try:
        case = create_case(db, payload, officer_id=officer.officer_id, terminal_ip=request.client.host if request.client else "unknown")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    db.commit()
    return db.scalar(select(Case).options(selectinload(Case.victims), selectinload(Case.suspects), selectinload(Case.entities), selectinload(Case.evidence)).where(Case.case_id == case.case_id))


@router.get("", response_model=list[CaseOut])
def list_cases(db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> list[Case]:
    stmt = select(Case).options(selectinload(Case.victims), selectinload(Case.suspects), selectinload(Case.entities), selectinload(Case.evidence)).order_by(Case.created_at.desc())
    if officer.role not in {"ADMIN", "READ_ONLY"}:
        stmt = stmt.where(Case.assigned_officer_id == officer.officer_id)
    return list(db.scalars(stmt).all())


@router.get("/{case_id}", response_model=CaseOut)
def get_case(case_id: str, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> Case:
    case = db.scalar(select(Case).options(selectinload(Case.victims), selectinload(Case.suspects), selectinload(Case.entities), selectinload(Case.evidence)).where(Case.case_id == case_id))
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    if not can_access_case(officer, case.assigned_officer_id, shared=officer.role == "READ_ONLY"):
        raise HTTPException(status_code=403, detail="Case access denied")
    return case


@router.post("/1930-webhook", response_model=CaseOut)
def webhook_1930(payload: Webhook1930, request: Request, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> Case:
    case_payload = CaseCreate(
        complaint_id=payload.complaint_id,
        crime_type=payload.crime_type,
        source="1930",
        narrative=payload.narrative,
        amount_lost=payload.amount_lost,
        victim=payload.victim,
        entities=payload.entities,
    )
    try:
        case = create_case(db, case_payload, officer_id=officer.officer_id, terminal_ip=request.client.host if request.client else "unknown")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    db.commit()
    return db.scalar(select(Case).options(selectinload(Case.victims), selectinload(Case.suspects), selectinload(Case.entities), selectinload(Case.evidence)).where(Case.case_id == case.case_id))
