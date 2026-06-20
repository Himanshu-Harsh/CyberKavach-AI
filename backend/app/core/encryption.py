from __future__ import annotations

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy.types import LargeBinary, TypeDecorator

from app.core.config import settings


class EncryptedString(TypeDecorator):
    """Column-level Fernet encryption for victim PII."""

    impl = LargeBinary
    cache_ok = True

    @staticmethod
    def _fernet() -> Fernet:
        if not settings.pii_encryption_key:
            raise RuntimeError("CK_PII_ENCRYPTION_KEY must be configured before storing victim PII")
        return Fernet(settings.pii_encryption_key.encode())

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return self._fernet().encrypt(str(value).encode("utf-8"))

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        try:
            return self._fernet().decrypt(value).decode("utf-8")
        except InvalidToken as exc:
            raise RuntimeError("Unable to decrypt protected PII") from exc

