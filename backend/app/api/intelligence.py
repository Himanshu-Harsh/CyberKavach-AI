from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import current_officer
from app.models import Alert, Case, Officer, Victim
from app.services.graph import graph_payload_for_case

router = APIRouter(prefix="/api", tags=["intelligence"])


@router.get("/graph/{case_id}")
def graph(case_id: str, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> dict:
    return graph_payload_for_case(db, case_id)


@router.get("/heatmap")
def heatmap(db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> list[dict]:
    rows = db.execute(
        select(Victim.address_tehsil, func.count(Case.case_id))
        .join(Case, Case.case_id == Victim.case_id)
        .group_by(Victim.address_tehsil)
    ).all()
    return [{"tehsil": row[0], "case_count": row[1]} for row in rows]


@router.get("/alerts")
def alerts(db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> list[dict]:
    rows = db.scalars(select(Alert).order_by(Alert.created_at.desc()).limit(100)).all()
    return [
        {
            "alert_id": row.alert_id,
            "severity": row.severity,
            "audience": row.audience,
            "case_id": row.case_id,
            "title": row.title,
            "message": row.message,
            "created_at": row.created_at,
        }
        for row in rows
    ]
