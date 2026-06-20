from __future__ import annotations

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.core.ids import new_id
from app.models import CaseLink, Entity, IOC


def find_cross_case_entity_links(db: Session, case_id: str) -> list[CaseLink]:
    created: list[CaseLink] = []
    entities = db.scalars(select(Entity).where(Entity.case_id == case_id)).all()
    for entity in entities:
        matches = db.scalars(
            select(Entity).where(
                and_(
                    Entity.case_id != case_id,
                    Entity.entity_type == entity.entity_type,
                    Entity.entity_value == entity.entity_value,
                )
            )
        ).all()
        for match in matches:
            a, b = sorted([case_id, match.case_id])
            existing = db.scalar(
                select(CaseLink).where(
                    CaseLink.case_id_a == a,
                    CaseLink.case_id_b == b,
                    CaseLink.entity_type == entity.entity_type,
                    CaseLink.entity_value == entity.entity_value,
                )
            )
            if existing:
                continue
            link = CaseLink(
                link_id=new_id("lnk"),
                case_id_a=a,
                case_id_b=b,
                entity_type=entity.entity_type,
                entity_value=entity.entity_value,
                source="ENTITY_MATCH",
            )
            db.add(link)
            created.append(link)
    return created


def graph_payload_for_case(db: Session, case_id: str) -> dict:
    nodes = [{"id": case_id, "label": case_id, "group": "case"}]
    edges = []
    for entity in db.scalars(select(Entity).where(Entity.case_id == case_id)):
        nodes.append({"id": entity.entity_id, "label": f"{entity.entity_type}: {entity.entity_value}", "group": "entity"})
        edges.append({"from": case_id, "to": entity.entity_id, "label": "HAS_ENTITY"})
    for ioc in db.scalars(select(IOC).where(IOC.case_id == case_id)):
        nodes.append({"id": ioc.ioc_id, "label": f"{ioc.ioc_type}: {ioc.ioc_value}", "group": "ioc"})
        edges.append({"from": case_id, "to": ioc.ioc_id, "label": "HAS_IOC"})
    for link in db.scalars(select(CaseLink).where((CaseLink.case_id_a == case_id) | (CaseLink.case_id_b == case_id))):
        other = link.case_id_b if link.case_id_a == case_id else link.case_id_a
        nodes.append({"id": other, "label": other, "group": "linked_case"})
        edges.append({"from": case_id, "to": other, "label": f"SHARES {link.entity_type}"})
    return {"nodes": nodes, "edges": edges}
