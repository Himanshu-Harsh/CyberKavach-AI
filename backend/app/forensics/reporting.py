from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.ids import new_id
from app.models import EvidenceFile, ForensicJob, ForensicReport
from app.services.artifacts import sha256_file


REPORT_SECTIONS = [
    "Executive Summary / कार्यकारी सारांश",
    "Artifact Details",
    "Malware Identification",
    "Process Analysis",
    "Network IOCs",
    "OSINT Findings",
    "IOCs Extracted",
    "Risk Assessment",
    "Tool Audit Trail",
]


def _line_writer(pdf: canvas.Canvas):
    y = 800

    def write(text: str, *, heading: bool = False) -> None:
        nonlocal y
        if y < 70:
            pdf.showPage()
            y = 800
        pdf.setFont("Helvetica-Bold" if heading else "Helvetica", 11 if heading else 9)
        pdf.drawString(40, y, text[:115])
        y -= 18 if heading else 13

    return write


def generate_report(db: Session, *, job: ForensicJob, evidence: EvidenceFile, findings: list, iocs: list) -> ForensicReport:
    report_id = new_id("rpt")
    out_dir = settings.forensic_output_root / job.case_id / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{report_id}.pdf"
    pdf = canvas.Canvas(str(path), pagesize=A4)
    write = _line_writer(pdf)
    write("CyberKavach AI - ForensIQ Forensic Report", heading=True)
    write(f"Report ID: {report_id}")
    write(f"Job ID: {job.job_id}")
    for section in REPORT_SECTIONS:
        write(section, heading=True)
        if section.startswith("Executive"):
            write(job.ai_summary_en or "Automated forensic analysis completed.")
            write(job.ai_summary_hi or "स्वचालित फॉरेंसिक विश्लेषण पूरा हुआ।")
        elif section == "Artifact Details":
            write(f"Filename: {evidence.filename}")
            write(f"SHA-256: {evidence.sha256_hash}")
            write(f"Artifact Type: {evidence.artifact_type}")
        elif section == "IOCs Extracted":
            for ioc in iocs[:60]:
                write(f"{ioc.ioc_type}: {ioc.ioc_value} [{ioc.threat_level}]")
        elif section == "Risk Assessment":
            write(f"Risk Level: {job.risk_level or 'UNKNOWN'}")
            write(f"Confidence Score: {job.confidence_score or 0}")
        elif section == "Tool Audit Trail":
            for finding in findings[:60]:
                write(f"{finding.tool_name} {finding.tool_version} output={finding.output_hash}")
    pdf.save()
    digest = sha256_file(path)
    report_evidence = EvidenceFile(
        evidence_id=new_id("evd"),
        case_id=job.case_id,
        parent_evidence_id=evidence.evidence_id,
        filename=path.name,
        sha256_hash=digest,
        client_sha256=digest,
        file_type="application/pdf",
        artifact_type="document",
        evidence_type="FORENSIC_REPORT",
        storage_path=str(path),
        size_bytes=path.stat().st_size,
        uploaded_by=job.requested_by,
        malware_status="NOT_APPLICABLE",
    )
    db.add(report_evidence)
    report = ForensicReport(
        report_id=report_id,
        job_id=job.job_id,
        case_id=job.case_id,
        evidence_id=report_evidence.evidence_id,
        report_sha256=digest,
        storage_path=str(path),
        ai_summary_hi=job.ai_summary_hi or "स्वचालित फॉरेंसिक विश्लेषण पूरा हुआ।",
        ai_summary_en=job.ai_summary_en or "Automated forensic analysis completed.",
    )
    db.add(report)
    return report
