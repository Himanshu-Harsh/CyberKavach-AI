from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    environment: str = os.getenv("CK_ENVIRONMENT", "development")
    database_url: str = os.getenv("CK_DATABASE_URL", "sqlite:///./cyberkavach.db")
    redis_url: str = os.getenv("CK_REDIS_URL", "redis://localhost:6379/0")
    neo4j_uri: str = os.getenv("CK_NEO4J_URI", "bolt://localhost:7687")
    neo4j_user: str = os.getenv("CK_NEO4J_USER", "neo4j")
    neo4j_password: str = os.getenv("CK_NEO4J_PASSWORD", "")
    jwt_private_key_path: str = os.getenv("CK_JWT_PRIVATE_KEY_PATH", "secrets/jwt_private.pem")
    jwt_public_key_path: str = os.getenv("CK_JWT_PUBLIC_KEY_PATH", "secrets/jwt_public.pem")
    pii_encryption_key: str = os.getenv("CK_PII_ENCRYPTION_KEY", "")
    evidence_root: Path = Path(os.getenv("CK_EVIDENCE_ROOT", "./data/evidence"))
    forensic_output_root: Path = Path(os.getenv("CK_FORENSIC_OUTPUT_ROOT", "./data/forensic_outputs"))
    dev_admin_password: str = os.getenv("CK_DEV_ADMIN_PASSWORD", "")
    allowed_origins: tuple[str, ...] = tuple(
        x.strip() for x in os.getenv("CK_ALLOWED_ORIGINS", "http://localhost:5173").split(",") if x.strip()
    )
    gemini_api_key: str = os.getenv("CK_GEMINI_API_KEY", "")
    openai_api_key: str = os.getenv("CK_OPENAI_API_KEY", "")
    virustotal_api_key: str = os.getenv("CK_VIRUSTOTAL_API_KEY", "")
    shodan_api_key: str = os.getenv("CK_SHODAN_API_KEY", "")
    abuseipdb_api_key: str = os.getenv("CK_ABUSEIPDB_API_KEY", "")
    ollama_url: str = os.getenv("CK_OLLAMA_URL", "http://localhost:11434")
    session_hours: int = 8
    max_upload_bytes: int = 500 * 1024 * 1024
    enable_docs: bool = _bool("CK_ENABLE_DOCS", True)
    worker_poll_seconds: int = int(os.getenv("CK_WORKER_POLL_SECONDS", "10"))


settings = Settings()
