from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.models import AuditLog


def write_audit(
    db: Session,
    *,
    officer_id: str | None,
    action_type: str,
    target_id: str | None,
    terminal_ip: str = "system",
    details: dict[str, Any] | None = None,
) -> AuditLog:
    row = AuditLog(
        log_id=new_id("aud"),
        officer_id=officer_id,
        action_type=action_type,
        target_id=target_id,
        terminal_ip=terminal_ip,
        details=details or {},
    )
    db.add(row)
    return row
