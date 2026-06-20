from __future__ import annotations

import time

from sqlalchemy import select

from app.core.config import settings
from app.core.database import SessionLocal
from app.models import Case
from app.services.graph import find_cross_case_entity_links


def process_once() -> int:
    created = 0
    with SessionLocal() as db:
        case_ids = db.scalars(select(Case.case_id)).all()
        for case_id in case_ids:
            created += len(find_cross_case_entity_links(db, case_id))
        db.commit()
    return created


def main() -> None:
    while True:
        process_once()
        time.sleep(settings.worker_poll_seconds)


if __name__ == "__main__":
    main()
