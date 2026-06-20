from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, get_db
from app.core.security import current_officer, require_roles
from app.forensics.runner import create_job, execute_job
from app.models import EvidenceFile, ForensicFinding, ForensicJob, ForensicReport, IOC, Officer
from app.schemas import FindingOut, IOCOut, JobCreate, JobOut, PlanUpdate, ReportOut

router = APIRouter(prefix="/api/forensics", tags=["forensics"])


def _run_job(job_id: str) -> None:
    with SessionLocal() as db:
        job = db.get(ForensicJob, job_id)
        if job:
            execute_job(db, job=job)
            db.commit()


@router.post("/jobs", response_model=JobOut)
def submit_job(
    payload: JobCreate,
    background: BackgroundTasks,
    db: Session = Depends(get_db),
    officer: Officer = Depends(require_roles("ADMIN", "SENIOR_IO", "JUNIOR_IO")),
) -> ForensicJob:
    evidence = db.get(EvidenceFile, payload.evidence_id)
    if not evidence or evidence.case_id != payload.case_id:
        raise HTTPException(status_code=404, detail="Evidence not found for case")
    job = create_job(db, evidence=evidence, requested_by=officer.officer_id, prompt=payload.prompt, external_calls_enabled=payload.external_calls_enabled)
    db.commit()
    background.add_task(_run_job, job.job_id)
    db.refresh(job)
    return job


@router.post("/jobs/{job_id}/plan", response_model=JobOut)
def update_plan(job_id: str, payload: PlanUpdate, db: Session = Depends(get_db), officer: Officer = Depends(require_roles("ADMIN", "SENIOR_IO"))) -> ForensicJob:
    job = db.get(ForensicJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    job.execution_plan = {**job.execution_plan, "steps": payload.steps}
    db.commit()
    db.refresh(job)
    return job


@router.get("/jobs/{job_id}/status", response_model=JobOut)
def job_status(job_id: str, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> ForensicJob:
    job = db.get(ForensicJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/jobs/{job_id}/report")
def job_report(job_id: str, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> FileResponse:
    report = db.scalar(select(ForensicReport).where(ForensicReport.job_id == job_id))
    if not report:
        raise HTTPException(status_code=404, detail="Report not ready")
    return FileResponse(report.storage_path, filename=f"{report.report_id}.pdf", media_type="application/pdf")


@router.get("/jobs/{job_id}/report/meta", response_model=ReportOut)
def job_report_meta(job_id: str, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> ForensicReport:
    report = db.scalar(select(ForensicReport).where(ForensicReport.job_id == job_id))
    if not report:
        raise HTTPException(status_code=404, detail="Report not ready")
    return report


@router.get("/jobs", response_model=list[JobOut])
def list_jobs(db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> list[ForensicJob]:
    return list(db.scalars(select(ForensicJob).order_by(ForensicJob.created_at.desc())).all())


@router.get("/iocs/{case_id}", response_model=list[IOCOut])
def iocs(case_id: str, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> list[IOC]:
    return list(db.scalars(select(IOC).where(IOC.case_id == case_id).order_by(IOC.created_at.desc())).all())


@router.get("/findings/{job_id}", response_model=list[FindingOut])
def findings(job_id: str, db: Session = Depends(get_db), officer: Officer = Depends(current_officer)) -> list[ForensicFinding]:
    return list(db.scalars(select(ForensicFinding).where(ForensicFinding.job_id == job_id).order_by(ForensicFinding.created_at.desc())).all())
