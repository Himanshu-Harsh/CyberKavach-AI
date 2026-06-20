from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


Role = Literal["ADMIN", "SENIOR_IO", "JUNIOR_IO", "READ_ONLY"]


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    badge_number: str = Field(min_length=2, max_length=64)
    password: str = Field(min_length=8, max_length=256)


class OfficerOut(ORMModel):
    officer_id: str
    name: str
    rank: str
    role: Role
    badge_number: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = 28800
    officer: OfficerOut


class VictimIn(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    phone: str = Field(min_length=8, max_length=24)
    aadhaar: str | None = Field(default=None, min_length=12, max_length=16)
    address_tehsil: str = Field(min_length=2, max_length=120)


class SuspectIn(BaseModel):
    name: str | None = Field(default=None, max_length=160)
    phone: str | None = Field(default=None, max_length=24)


class EntityIn(BaseModel):
    entity_type: Literal["PHONE", "BANK_ACCOUNT", "IP", "EMAIL", "URL", "DOMAIN", "IMEI", "FILE_HASH"]
    entity_value: str = Field(min_length=2, max_length=512)


class CaseCreate(BaseModel):
    complaint_id: str | None = Field(default=None, max_length=64)
    crime_type: str = Field(min_length=2, max_length=120)
    source: Literal["MANUAL", "NCRP", "1930"] = "MANUAL"
    narrative: str = Field(min_length=50, max_length=20_000)
    amount_lost: Decimal = Field(default=0, ge=0)
    assigned_officer_id: str | None = None
    victim: VictimIn
    suspects: list[SuspectIn] = Field(default_factory=list)
    entities: list[EntityIn] = Field(min_length=1)


class EntityOut(ORMModel):
    entity_id: str
    entity_type: str
    entity_value: str
    source: str


class VictimOut(ORMModel):
    victim_id: str
    name: str
    phone: str
    aadhaar: str | None
    address_tehsil: str


class SuspectOut(ORMModel):
    suspect_id: str
    name: str | None
    phone: str | None


class EvidenceOut(ORMModel):
    evidence_id: str
    case_id: str
    parent_evidence_id: str | None
    filename: str
    sha256_hash: str
    file_type: str
    artifact_type: str
    evidence_type: str
    size_bytes: int
    malware_status: str
    uploaded_at: datetime


class CaseOut(ORMModel):
    case_id: str
    complaint_id: str | None
    crime_type: str
    status: str
    assigned_officer_id: str
    source: str
    narrative: str
    amount_lost: Decimal
    fund_recovery_deadline: datetime | None
    created_at: datetime
    victims: list[VictimOut] = []
    suspects: list[SuspectOut] = []
    entities: list[EntityOut] = []
    evidence: list[EvidenceOut] = []


class JobCreate(BaseModel):
    evidence_id: str
    case_id: str
    prompt: str = Field(min_length=3, max_length=2000)
    external_calls_enabled: bool = True


class PlanUpdate(BaseModel):
    steps: list[dict[str, Any]] = Field(min_length=1)


class JobOut(ORMModel):
    job_id: str
    case_id: str
    evidence_id: str
    status: str
    prompt: str
    execution_plan: dict[str, Any]
    tools_used: list[Any]
    progress_percent: int
    errors: list[Any]
    risk_level: str | None
    confidence_score: Decimal | None
    ai_summary_hi: str | None
    ai_summary_en: str | None
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime


class FindingOut(ORMModel):
    finding_id: str
    tool_name: str
    tool_version: str
    command_used: list[Any]
    input_file_hash: str
    output_hash: str
    structured_output: dict[str, Any]
    confidence_score: Decimal
    ruleset_version: str | None
    duration_seconds: int


class IOCOut(ORMModel):
    ioc_id: str
    ioc_type: str
    ioc_value: str
    threat_level: str
    source_tool: str
    detection_count: int | None
    abuse_score: int | None
    graph_node_id: str | None
    enriched_properties: dict[str, Any]


class ReportOut(ORMModel):
    report_id: str
    job_id: str
    case_id: str
    evidence_id: str
    report_sha256: str
    storage_path: str
    generated_at: datetime
    ai_summary_hi: str
    ai_summary_en: str


class FIRGenerate(BaseModel):
    case_id: str
    forensic_job_ids: list[str] = Field(default_factory=list)


class Webhook1930(BaseModel):
    complaint_id: str
    crime_type: str
    narrative: str = Field(min_length=50)
    amount_lost: Decimal = Field(ge=0)
    victim: VictimIn
    entities: list[EntityIn] = Field(min_length=1)
