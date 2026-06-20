from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import LegalSection


LEGAL_MAPPINGS: dict[str, dict[str, list[str]]] = {
    "UPI Fraud": {
        "bns_sections": ["318(4)", "316(2)"],
        "it_act_sections": ["66C", "66D"],
        "additional_acts": ["Payment and Settlement Systems Act"],
    },
    "Phishing": {
        "bns_sections": ["318(4)", "319(2)"],
        "it_act_sections": ["66C", "66D"],
        "additional_acts": [],
    },
    "Malware Attack": {
        "bns_sections": ["324(4)", "351(2)"],
        "it_act_sections": ["43", "66", "66F"],
        "additional_acts": [],
    },
    "Identity Theft": {
        "bns_sections": ["319(2)", "318(4)"],
        "it_act_sections": ["66C"],
        "additional_acts": [],
    },
    "Investment Fraud": {
        "bns_sections": ["318(4)", "316(2)"],
        "it_act_sections": ["66D"],
        "additional_acts": ["Banning of Unregulated Deposit Schemes Act"],
    },
    "Loan App Harassment": {
        "bns_sections": ["308(2)", "351(2)", "352"],
        "it_act_sections": ["66E", "67"],
        "additional_acts": ["Information Technology Intermediary Guidelines"],
    },
}


def seed_legal_sections(db: Session) -> None:
    for crime_type, sections in LEGAL_MAPPINGS.items():
        existing = db.get(LegalSection, crime_type)
        if existing:
            continue
        db.add(LegalSection(crime_type=crime_type, **sections))


def sections_for(crime_type: str) -> dict[str, list[str]]:
    if crime_type in LEGAL_MAPPINGS:
        return LEGAL_MAPPINGS[crime_type]
    return {"bns_sections": ["318(4)"], "it_act_sections": ["66D"], "additional_acts": []}
