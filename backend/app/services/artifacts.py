from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import BinaryIO

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings


ARTIFACT_EXTENSIONS: dict[str, set[str]] = {
    "memory_dump": {".raw", ".mem", ".vmem", ".dmp"},
    "disk_image": {".e01", ".dd", ".img", ".001", ".vhd", ".vmdk"},
    "apk": {".apk", ".xapk"},
    "network_capture": {".pcap", ".pcapng", ".cap"},
    "log_file": {".log", ".txt", ".evtx", ".json", ".csv"},
    "email_artifact": {".eml", ".msg", ".mbox"},
    "document": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx"},
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def detect_artifact_type(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    for artifact_type, suffixes in ARTIFACT_EXTENSIONS.items():
        if suffix in suffixes:
            return artifact_type
    return "hash_or_binary"


def safe_filename(filename: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(filename).name).strip("._")
    return cleaned[:180] or "artifact.bin"


def evidence_path(case_id: str, evidence_id: str, filename: str) -> Path:
    root = settings.evidence_root.resolve()
    target_dir = root / case_id / evidence_id
    target_dir.mkdir(parents=True, exist_ok=True)
    target = (target_dir / safe_filename(filename)).resolve()
    if root not in target.parents:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsafe evidence path")
    return target


async def store_upload(upload: UploadFile, target: Path, *, max_bytes: int | None = None) -> tuple[int, str]:
    limit = max_bytes or settings.max_upload_bytes
    digest = hashlib.sha256()
    size = 0
    with target.open("wb") as handle:
        while True:
            chunk = await upload.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > limit:
                target.unlink(missing_ok=True)
                raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Artifact exceeds 500 MB")
            digest.update(chunk)
            handle.write(chunk)
    return size, digest.hexdigest()


def write_json_artifact(path: Path, payload: dict) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return sha256_file(path)


def stream_sha256(handle: BinaryIO) -> str:
    pos = handle.tell()
    handle.seek(0)
    digest = hashlib.sha256()
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        digest.update(chunk)
    handle.seek(pos)
    return digest.hexdigest()
