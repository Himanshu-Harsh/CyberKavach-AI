from __future__ import annotations

import time

from sqlalchemy import select

from app.core.config import settings
from app.core.database import SessionLocal
from app.forensics.runner import execute_job
from app.models import ForensicJob


def process_once() -> int:
    processed = 0
    with SessionLocal() as db:
        jobs = db.scalars(
            select(ForensicJob)
            .where(ForensicJob.status.in_(["PLANNING", "QUEUED"]))
            .order_by(ForensicJob.created_at.asc())
            .limit(5)
        ).all()
        for job in jobs:
            execute_job(db, job=job)
            processed += 1
        db.commit()
    return processed


def main() -> None:
    while True:
        process_once()
        time.sleep(settings.worker_poll_seconds)


if __name__ == "__main__":
    main()
