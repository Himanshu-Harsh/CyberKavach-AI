from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.api import auth, cases, evidence, fir, forensics, intelligence
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.core.ids import new_id
from app.core.security import hash_password
from app.models import Officer
from app.services.legal import seed_legal_sections

app = FastAPI(
    title="CyberKavach AI",
    docs_url="/api/docs" if settings.enable_docs else None,
    redoc_url="/api/redoc" if settings.enable_docs else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.allowed_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(cases.router)
app.include_router(evidence.router)
app.include_router(forensics.router)
app.include_router(fir.router)
app.include_router(intelligence.router)


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(bind=engine)
    settings.evidence_root.mkdir(parents=True, exist_ok=True)
    settings.forensic_output_root.mkdir(parents=True, exist_ok=True)
    with SessionLocal() as db:
        seed_legal_sections(db)
        if settings.dev_admin_password and not db.scalar(select(Officer).where(Officer.badge_number == "CK-ADMIN")):
            db.add(
                Officer(
                    officer_id=new_id("off"),
                    name="Development Admin",
                    rank="Inspector",
                    role="ADMIN",
                    badge_number="CK-ADMIN",
                    password_hash=hash_password(settings.dev_admin_password),
                )
            )
        db.commit()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
