from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.models import Case, Entity, Suspect, Victim
from app.schemas import CaseCreate
from app.services.audit import write_audit
from app.services.alerts import create_alert
from app.services.graph import find_cross_case_entity_links
from app.services.normalization import normalize_entity


def create_case(db: Session, payload: CaseCreate, *, officer_id: str, terminal_ip: str = "system") -> Case:
    case_id = new_id("cas")
    assigned = payload.assigned_officer_id or officer_id
    deadline = datetime.utcnow() + timedelta(hours=72) if payload.source == "1930" else None
    case = Case(
        case_id=case_id,
        complaint_id=payload.complaint_id,
        crime_type=payload.crime_type,
        source=payload.source,
        narrative=payload.narrative,
        amount_lost=payload.amount_lost,
        assigned_officer_id=assigned,
        fund_recovery_deadline=deadline,
    )
    db.add(case)
    db.add(Victim(victim_id=new_id("vic"), case_id=case_id, **payload.victim.model_dump()))
    for suspect in payload.suspects:
        db.add(Suspect(suspect_id=new_id("sus"), case_id=case_id, **suspect.model_dump()))
    for entity in payload.entities:
        db.add(
            Entity(
                entity_id=new_id("ent"),
                case_id=case_id,
                entity_type=entity.entity_type,
                entity_value=normalize_entity(entity.entity_type, entity.entity_value),
                source=payload.source,
            )
        )
    write_audit(db, officer_id=officer_id, action_type="CASE_CREATED", target_id=case_id, terminal_ip=terminal_ip)
    if payload.source == "1930":
        create_alert(
            db,
            severity="HIGH",
            audience="ASSIGNED_OFFICER",
            case_id=case_id,
            assigned_officer_id=assigned,
            title="1930 fund recovery deadline",
            message="New 1930 complaint requires fund-freeze action within 72 hours.",
        )
    db.flush()
    find_cross_case_entity_links(db, case_id)
    return case
