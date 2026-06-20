from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models import Officer


password_hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=4)
bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False


def _read_key(path: str) -> str:
    key_path = Path(path)
    if not key_path.exists():
        raise RuntimeError(f"Required JWT key is missing: {key_path}")
    return key_path.read_text(encoding="utf-8")


def create_access_token(officer: Officer) -> str:
    now = datetime.utcnow()
    payload = {
        "sub": officer.officer_id,
        "role": officer.role,
        "badge": officer.badge_number,
        "iat": now,
        "exp": now + timedelta(hours=settings.session_hours),
        "jti": f"{officer.officer_id}:{now.timestamp()}",
    }
    return jwt.encode(payload, _read_key(settings.jwt_private_key_path), algorithm="RS256")


def current_officer(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> Officer:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    try:
        payload = jwt.decode(
            credentials.credentials,
            _read_key(settings.jwt_public_key_path),
            algorithms=["RS256"],
            options={"require": ["exp", "sub", "iat", "jti"]},
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired session") from exc
    officer = db.get(Officer, payload["sub"])
    if not officer or not officer.is_active:
        raise HTTPException(status_code=401, detail="Officer account is inactive")
    return officer


def require_roles(*roles: str):
    def dependency(officer: Officer = Depends(current_officer)) -> Officer:
        if officer.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient role for this action")
        return officer

    return dependency


def can_access_case(officer: Officer, assigned_officer_id: str, *, shared: bool = False) -> bool:
    if officer.role == "ADMIN":
        return True
    if officer.role in {"SENIOR_IO", "JUNIOR_IO"}:
        return officer.officer_id == assigned_officer_id
    return shared

