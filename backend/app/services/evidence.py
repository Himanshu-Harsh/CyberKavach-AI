from __future__ import annotations

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.models import EvidenceFile
from app.services.artifacts import detect_artifact_type, evidence_path, store_upload
from app.services.audit import write_audit


async def upload_evidence(
    db: Session,
    *,
    case_id: str,
    upload: UploadFile,
    client_sha256: str,
    officer_id: str,
    parent_evidence_id: str | None = None,
    evidence_type: str = "ARTIFACT",
    terminal_ip: str = "system",
) -> EvidenceFile:
    evidence_id = new_id("evd")
    target = evidence_path(case_id, evidence_id, upload.filename or "artifact.bin")
    size, server_hash = await store_upload(upload, target)
    if client_sha256.lower() != server_hash:
        target.unlink(missing_ok=True)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Client/server SHA-256 mismatch")
    artifact_type = detect_artifact_type(upload.filename or "")
    evidence = EvidenceFile(
        evidence_id=evidence_id,
        case_id=case_id,
        parent_evidence_id=parent_evidence_id,
        filename=upload.filename or target.name,
        sha256_hash=server_hash,
        client_sha256=client_sha256.lower(),
        file_type=upload.content_type or "application/octet-stream",
        artifact_type=artifact_type,
        evidence_type=evidence_type,
        storage_path=str(target),
        size_bytes=size,
        uploaded_by=officer_id,
    )
    db.add(evidence)
    write_audit(
        db,
        officer_id=officer_id,
        action_type="EVIDENCE_UPLOADED",
        target_id=evidence_id,
        terminal_ip=terminal_ip,
        details={"case_id": case_id, "sha256": server_hash, "artifact_type": artifact_type},
    )
    return evidence
