from __future__ import annotations

import secrets
from datetime import datetime


def new_id(prefix: str) -> str:
    stamp = datetime.utcnow().strftime("%y%m%d")
    return f"{prefix}-{stamp}-{secrets.token_hex(4).upper()}"

