from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.forensics.correlation import correlate
from app.forensics.ioc import extract_iocs
from app.forensics.planner import build_plan
from app.forensics.reporting import generate_report
from app.forensics.tools import TOOL_MAP, ToolResult, osint_enricher
from app.models import EvidenceFile, ForensicFinding, ForensicJob, IOC
from app.services.audit import write_audit
from app.services.alerts import create_alert


def create_job(db: Session, *, evidence: EvidenceFile, requested_by: str, prompt: str, external_calls_enabled: bool) -> ForensicJob:
    plan = build_plan(evidence.artifact_type, prompt, external_calls_enabled=external_calls_enabled)
    job = ForensicJob(
        job_id=new_id("job"),
        case_id=evidence.case_id,
        evidence_id=evidence.evidence_id,
        requested_by=requested_by,
        prompt=prompt,
        execution_plan=plan,
        external_calls_enabled=external_calls_enabled,
    )
    db.add(job)
    write_audit(db, officer_id=requested_by, action_type="FORENSIC_JOB_CREATED", target_id=job.job_id)
    return job


def _save_finding(db: Session, *, job: ForensicJob, evidence: EvidenceFile, result: ToolResult) -> ForensicFinding:
    finding = ForensicFinding(
        finding_id=new_id("fnd"),
        job_id=job.job_id,
        tool_name=result.tool_name,
        tool_version=result.tool_version,
        command_used=result.command_used,
        input_file_hash=evidence.sha256_hash,
        output_hash=result.output_hash,
        raw_output_path="inline-json",
        structured_output=result.structured_output,
        confidence_score=Decimal(str(result.confidence_score)).quantize(Decimal("0.001")),
        ruleset_version=result.ruleset_version,
        duration_seconds=result.duration_seconds,
    )
    db.add(finding)
    return finding


def execute_job(db: Session, *, job: ForensicJob) -> ForensicJob:
    evidence = db.get(EvidenceFile, job.evidence_id)
    if evidence is None:
        job.status = "FAILED"
        job.errors = ["Evidence not found"]
        return job
    job.status = "RUNNING"
    job.started_at = __import__("datetime").datetime.utcnow()
    path = Path(evidence.storage_path)
    findings: list[ForensicFinding] = []
    raw_ioc_records: list[dict] = []
    errors: list[str] = []
    steps = [step for step in job.execution_plan.get("steps", []) if step.get("enabled", True)]
    total = max(len(steps), 1)
    for index, step in enumerate(steps, start=1):
        tool_name = step["tool"]
        if tool_name == "osint_enricher":
            continue
        tool = TOOL_MAP.get(tool_name)
        if not tool:
            errors.append(f"Unsupported tool: {tool_name}")
            continue
        result = tool(path)
        finding = _save_finding(db, job=job, evidence=evidence, result=result)
        findings.append(finding)
        errors.extend(result.errors)
        ioc_text = result.raw_text + "\n" + str(result.structured_output)
        for extracted in extract_iocs(ioc_text, source_tool=result.tool_name):
            raw_ioc_records.append({"ioc_type": extracted.ioc_type, "ioc_value": extracted.ioc_value, "source_tool": extracted.source_tool})
        job.progress_percent = int(index * 90 / total)
        db.flush()
    summary = correlate(raw_ioc_records)
    if any(step.get("tool") == "osint_enricher" and step.get("enabled", True) for step in steps):
        result = osint_enricher(raw_ioc_records)
        findings.append(_save_finding(db, job=job, evidence=evidence, result=result))
    for record in summary["iocs"]:
        ioc = IOC(
            ioc_id=new_id("ioc"),
            job_id=job.job_id,
            case_id=job.case_id,
            ioc_type=record["ioc_type"],
            ioc_value=record["ioc_value"],
            threat_level=record["threat_level"],
            source_tool=",".join(record["sources"]),
            detection_count=None,
            abuse_score=None,
            enriched_properties={"confidence_score": str(record["confidence_score"])},
        )
        db.add(ioc)
    job.tools_used = [finding.tool_name for finding in findings]
    job.risk_level = summary["risk_level"]
    job.confidence_score = summary["confidence_score"]
    job.ai_summary_en = f"ForensIQ completed {len(findings)} tool runs and extracted {len(summary['iocs'])} correlated indicators."
    job.ai_summary_hi = f"ForensIQ ने {len(findings)} टूल रन पूरे किए और {len(summary['iocs'])} संकेतक निकाले।"
    job.errors = errors
    job.status = "COMPLETED" if not errors else "COMPLETED_WITH_WARNINGS"
    job.progress_percent = 100
    job.completed_at = __import__("datetime").datetime.utcnow()
    if job.risk_level == "HIGH":
        create_alert(
            db,
            severity="CRITICAL",
            audience="SENIOR_IO",
            case_id=job.case_id,
            assigned_officer_id=job.requested_by,
            title="High-risk forensic finding",
            message=f"ForensIQ job {job.job_id} produced high-confidence malicious indicators.",
        )
    db.flush()
    iocs = db.scalars(select(IOC).where(IOC.job_id == job.job_id)).all()
    generate_report(db, job=job, evidence=evidence, findings=findings, iocs=iocs)
    write_audit(db, officer_id=job.requested_by, action_type="FORENSIC_JOB_COMPLETED", target_id=job.job_id)
    return job
