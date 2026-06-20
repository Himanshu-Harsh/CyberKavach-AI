from __future__ import annotations

from pathlib import Path

from docx import Document
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.ids import new_id
from app.models import Case, FIRDraft, ForensicJob, IOC
from app.services.artifacts import sha256_file
from app.services.audit import write_audit
from app.services.legal import sections_for


def generate_fir(
    db: Session,
    *,
    case: Case,
    forensic_job_ids: list[str],
    generated_by: str,
    terminal_ip: str = "system",
) -> FIRDraft:
    sections = sections_for(case.crime_type)
    draft_id = new_id("fir")
    out_dir = settings.forensic_output_root / case.case_id / "fir"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{draft_id}.docx"

    doc = Document()
    doc.add_heading("CyberKavach AI - FIR Draft / प्राथमिकी मसौदा", 0)
    doc.add_paragraph(f"Case ID: {case.case_id}")
    doc.add_paragraph(f"Crime Type: {case.crime_type}")
    doc.add_paragraph(f"Amount Lost: {case.amount_lost}")
    doc.add_heading("Complaint Narrative / शिकायत विवरण", level=1)
    doc.add_paragraph(case.narrative)
    doc.add_heading("Suggested Legal Sections / प्रस्तावित धाराएँ", level=1)
    doc.add_paragraph("BNS: " + ", ".join(sections["bns_sections"]))
    doc.add_paragraph("IT Act: " + ", ".join(sections["it_act_sections"]))
    if sections["additional_acts"]:
        doc.add_paragraph("Additional Acts: " + ", ".join(sections["additional_acts"]))
    if forensic_job_ids:
        doc.add_heading("Technical Forensic Findings / तकनीकी फॉरेंसिक निष्कर्ष", level=1)
        jobs = db.scalars(select(ForensicJob).where(ForensicJob.job_id.in_(forensic_job_ids))).all()
        for job in jobs:
            doc.add_paragraph(f"Job {job.job_id}: {job.risk_level or 'UNKNOWN'} risk, confidence {job.confidence_score or 0}")
            if job.ai_summary_en:
                doc.add_paragraph(job.ai_summary_en)
            iocs = db.scalars(select(IOC).where(IOC.job_id == job.job_id)).all()
            if iocs:
                doc.add_paragraph("IOCs: " + ", ".join(f"{ioc.ioc_type}:{ioc.ioc_value}" for ioc in iocs[:20]))
    doc.add_paragraph("This draft requires officer review before official filing.")
    doc.save(path)
    digest = sha256_file(path)
    draft = FIRDraft(
        draft_id=draft_id,
        case_id=case.case_id,
        bns_sections=sections["bns_sections"],
        it_act_sections=sections["it_act_sections"],
        additional_acts=sections["additional_acts"],
        forensic_findings_included=forensic_job_ids,
        storage_path=str(path),
        sha256_hash=digest,
        generated_by=generated_by,
    )
    db.add(draft)
    write_audit(db, officer_id=generated_by, action_type="FIR_GENERATED", target_id=draft_id, terminal_ip=terminal_ip)
    return draft
