from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token, current_officer, verify_password
from app.models import Officer
from app.schemas import LoginRequest, OfficerOut, TokenResponse
from app.services.audit import write_audit

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    officer = db.scalar(select(Officer).where(Officer.badge_number == payload.badge_number))
    if not officer or not officer.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if officer.locked_until and officer.locked_until > datetime.utcnow():
        raise HTTPException(status_code=status.HTTP_423_LOCKED, detail="Officer account temporarily locked")
    if not verify_password(payload.password, officer.password_hash):
        officer.failed_login_attempts += 1
        if officer.failed_login_attempts >= 5:
            officer.locked_until = datetime.utcnow() + timedelta(minutes=15)
        write_audit(db, officer_id=officer.officer_id, action_type="LOGIN_FAILED", target_id=officer.officer_id, terminal_ip=request.client.host if request.client else "unknown")
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    officer.failed_login_attempts = 0
    officer.locked_until = None
    officer.last_login_ip = request.client.host if request.client else "unknown"
    write_audit(db, officer_id=officer.officer_id, action_type="LOGIN_SUCCESS", target_id=officer.officer_id, terminal_ip=officer.last_login_ip)
    token = create_access_token(officer)
    db.commit()
    return TokenResponse(access_token=token, officer=OfficerOut.model_validate(officer))


@router.get("/me", response_model=OfficerOut)
def me(officer: Officer = Depends(current_officer)) -> Officer:
    return officer
