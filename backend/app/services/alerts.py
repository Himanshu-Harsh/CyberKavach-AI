from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.models import Alert


def create_alert(
    db: Session,
    *,
    severity: str,
    audience: str,
    title: str,
    message: str,
    case_id: str | None = None,
    assigned_officer_id: str | None = None,
) -> Alert:
    alert = Alert(
        alert_id=new_id("alt"),
        severity=severity,
        audience=audience,
        case_id=case_id,
        assigned_officer_id=assigned_officer_id,
        title=title,
        message=message,
    )
    db.add(alert)
    return alert
