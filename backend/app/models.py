from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, JSON, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.encryption import EncryptedString


def utcnow() -> datetime:
    return datetime.utcnow()


class Officer(Base):
    __tablename__ = "officers"
    officer_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    rank: Mapped[str] = mapped_column(String(80))
    role: Mapped[str] = mapped_column(String(20), index=True)
    badge_number: Mapped[str] = mapped_column(String(64), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    failed_login_attempts: Mapped[int] = mapped_column(Integer, default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime)
    last_login_ip: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class Case(Base):
    __tablename__ = "cases"
    case_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    complaint_id: Mapped[str | None] = mapped_column(String(64), unique=True)
    crime_type: Mapped[str] = mapped_column(String(120), index=True)
    status: Mapped[str] = mapped_column(String(32), default="OPEN", index=True)
    assigned_officer_id: Mapped[str] = mapped_column(ForeignKey("officers.officer_id"), index=True)
    source: Mapped[str] = mapped_column(String(20), default="MANUAL")
    narrative: Mapped[str] = mapped_column(Text)
    amount_lost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0)
    fund_recovery_deadline: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)
    victims = relationship("Victim", cascade="all, delete-orphan")
    suspects = relationship("Suspect", cascade="all, delete-orphan")
    entities = relationship("Entity", cascade="all, delete-orphan")
    evidence = relationship("EvidenceFile", cascade="all, delete-orphan")


class Victim(Base):
    __tablename__ = "victims"
    victim_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    name: Mapped[str] = mapped_column(EncryptedString)
    phone: Mapped[str] = mapped_column(EncryptedString)
    aadhaar: Mapped[str | None] = mapped_column(EncryptedString)
    address_tehsil: Mapped[str] = mapped_column(String(120), index=True)


class Suspect(Base):
    __tablename__ = "suspects"
    suspect_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    name: Mapped[str | None] = mapped_column(String(160))
    phone: Mapped[str | None] = mapped_column(String(24))


class Entity(Base):
    __tablename__ = "entities"
    __table_args__ = (UniqueConstraint("case_id", "entity_type", "entity_value"),)
    entity_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(32), index=True)
    entity_value: Mapped[str] = mapped_column(String(512), index=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    source: Mapped[str] = mapped_column(String(20), default="MANUAL")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class EvidenceFile(Base):
    __tablename__ = "evidence_files"
    evidence_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    parent_evidence_id: Mapped[str | None] = mapped_column(ForeignKey("evidence_files.evidence_id"))
    filename: Mapped[str] = mapped_column(String(255))
    sha256_hash: Mapped[str] = mapped_column(String(64), index=True)
    client_sha256: Mapped[str] = mapped_column(String(64))
    file_type: Mapped[str] = mapped_column(String(64))
    artifact_type: Mapped[str] = mapped_column(String(32))
    evidence_type: Mapped[str] = mapped_column(String(32), default="ARTIFACT")
    storage_path: Mapped[str] = mapped_column(String(1024), unique=True)
    size_bytes: Mapped[int] = mapped_column(Integer)
    uploaded_by: Mapped[str] = mapped_column(ForeignKey("officers.officer_id"))
    malware_status: Mapped[str] = mapped_column(String(32), default="NOT_ANALYSED")
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class ForensicJob(Base):
    __tablename__ = "forensic_jobs"
    job_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    evidence_id: Mapped[str] = mapped_column(ForeignKey("evidence_files.evidence_id"), index=True)
    requested_by: Mapped[str] = mapped_column(ForeignKey("officers.officer_id"))
    status: Mapped[str] = mapped_column(String(20), default="PLANNING", index=True)
    prompt: Mapped[str] = mapped_column(Text)
    tools_used: Mapped[list] = mapped_column(JSON, default=list)
    execution_plan: Mapped[dict] = mapped_column(JSON, default=dict)
    ai_model: Mapped[str] = mapped_column(String(80), default="ollama/llama3")
    external_calls_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    progress_percent: Mapped[int] = mapped_column(Integer, default=0)
    errors: Mapped[list] = mapped_column(JSON, default=list)
    risk_level: Mapped[str | None] = mapped_column(String(16))
    confidence_score: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))
    ai_summary_hi: Mapped[str | None] = mapped_column(Text)
    ai_summary_en: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class ForensicFinding(Base):
    __tablename__ = "forensic_findings"
    finding_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    job_id: Mapped[str] = mapped_column(ForeignKey("forensic_jobs.job_id"), index=True)
    tool_name: Mapped[str] = mapped_column(String(80))
    tool_version: Mapped[str] = mapped_column(String(80))
    command_used: Mapped[list] = mapped_column(JSON, default=list)
    input_file_hash: Mapped[str] = mapped_column(String(64))
    output_hash: Mapped[str] = mapped_column(String(64))
    raw_output_path: Mapped[str] = mapped_column(String(1024))
    structured_output: Mapped[dict] = mapped_column(JSON, default=dict)
    confidence_score: Mapped[Decimal] = mapped_column(Numeric(4, 3), default=0)
    ruleset_version: Mapped[str | None] = mapped_column(String(80))
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class IOC(Base):
    __tablename__ = "iocs"
    __table_args__ = (UniqueConstraint("job_id", "ioc_type", "ioc_value"),)
    ioc_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    job_id: Mapped[str] = mapped_column(ForeignKey("forensic_jobs.job_id"), index=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    ioc_type: Mapped[str] = mapped_column(String(32), index=True)
    ioc_value: Mapped[str] = mapped_column(String(512), index=True)
    threat_level: Mapped[str] = mapped_column(String(16))
    source_tool: Mapped[str] = mapped_column(String(80))
    detection_count: Mapped[int | None] = mapped_column(Integer)
    abuse_score: Mapped[int | None] = mapped_column(Integer)
    graph_node_id: Mapped[str | None] = mapped_column(String(128))
    enriched_properties: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class ForensicReport(Base):
    __tablename__ = "forensic_reports"
    report_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    job_id: Mapped[str] = mapped_column(ForeignKey("forensic_jobs.job_id"), unique=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    evidence_id: Mapped[str] = mapped_column(ForeignKey("evidence_files.evidence_id"))
    report_sha256: Mapped[str] = mapped_column(String(64))
    storage_path: Mapped[str] = mapped_column(String(1024))
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    ai_summary_hi: Mapped[str] = mapped_column(Text)
    ai_summary_en: Mapped[str] = mapped_column(Text)


class AuditLog(Base):
    __tablename__ = "audit_log"
    log_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    officer_id: Mapped[str | None] = mapped_column(ForeignKey("officers.officer_id"), index=True)
    action_type: Mapped[str] = mapped_column(String(80), index=True)
    target_id: Mapped[str | None] = mapped_column(String(64), index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    terminal_ip: Mapped[str] = mapped_column(String(64))
    details: Mapped[dict] = mapped_column(JSON, default=dict)


class FIRDraft(Base):
    __tablename__ = "fir_drafts"
    draft_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    bns_sections: Mapped[list] = mapped_column(JSON, default=list)
    it_act_sections: Mapped[list] = mapped_column(JSON, default=list)
    additional_acts: Mapped[list] = mapped_column(JSON, default=list)
    forensic_findings_included: Mapped[list] = mapped_column(JSON, default=list)
    storage_path: Mapped[str] = mapped_column(String(1024))
    sha256_hash: Mapped[str] = mapped_column(String(64))
    generated_by: Mapped[str] = mapped_column(ForeignKey("officers.officer_id"))
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class Transaction(Base):
    __tablename__ = "transactions"
    txn_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    case_id: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    from_account: Mapped[str] = mapped_column(String(40), index=True)
    to_account: Mapped[str] = mapped_column(String(40), index=True)
    reference_number: Mapped[str | None] = mapped_column(String(80))
    txn_date: Mapped[datetime] = mapped_column(DateTime, index=True)


class LegalSection(Base):
    __tablename__ = "legal_sections"
    crime_type: Mapped[str] = mapped_column(String(120), primary_key=True)
    bns_sections: Mapped[list] = mapped_column(JSON, default=list)
    it_act_sections: Mapped[list] = mapped_column(JSON, default=list)
    additional_acts: Mapped[list] = mapped_column(JSON, default=list)


class CaseLink(Base):
    __tablename__ = "case_links"
    __table_args__ = (UniqueConstraint("case_id_a", "case_id_b", "entity_type", "entity_value"),)
    link_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    case_id_a: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    case_id_b: Mapped[str] = mapped_column(ForeignKey("cases.case_id"), index=True)
    entity_type: Mapped[str] = mapped_column(String(32))
    entity_value: Mapped[str] = mapped_column(String(512))
    source: Mapped[str] = mapped_column(String(32))
    discovered_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


class Alert(Base):
    __tablename__ = "alerts"
    alert_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    severity: Mapped[str] = mapped_column(String(16), index=True)
    audience: Mapped[str] = mapped_column(String(32), index=True)
    case_id: Mapped[str | None] = mapped_column(ForeignKey("cases.case_id"), index=True)
    assigned_officer_id: Mapped[str | None] = mapped_column(ForeignKey("officers.officer_id"))
    title: Mapped[str] = mapped_column(String(255))
    message: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)


Index("ix_entity_shared_match", Entity.entity_type, Entity.entity_value)
Index("ix_ioc_shared_match", IOC.ioc_type, IOC.ioc_value)

