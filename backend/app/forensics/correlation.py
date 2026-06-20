from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from typing import Any


def confidence_for(ioc_records: list[dict[str, Any]]) -> Decimal:
    tools = {record.get("source_tool") for record in ioc_records if record.get("source_tool")}
    if len(tools) >= 3:
        score = 0.9
    elif len(tools) == 2:
        score = 0.6
    else:
        score = 0.3
    if any((record.get("detection_count") or 0) > 20 for record in ioc_records):
        score += 0.2
    if any(record.get("source_tool") == "yara" for record in ioc_records):
        score += 0.3
    if any((record.get("abuse_score") or 0) > 50 for record in ioc_records):
        score += 0.2
    return Decimal(str(min(score, 1.0))).quantize(Decimal("0.001"))


def risk_from_confidence(confidence: Decimal) -> str:
    if confidence >= Decimal("0.800"):
        return "HIGH"
    if confidence >= Decimal("0.500"):
        return "MEDIUM"
    return "LOW"


def correlate(records: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        grouped[(record["ioc_type"], record["ioc_value"])].append(record)
    correlated = []
    max_confidence = Decimal("0.000")
    for (ioc_type, ioc_value), matches in grouped.items():
        confidence = confidence_for(matches)
        max_confidence = max(max_confidence, confidence)
        correlated.append(
            {
                "ioc_type": ioc_type,
                "ioc_value": ioc_value,
                "confidence_score": confidence,
                "threat_level": risk_from_confidence(confidence),
                "sources": sorted({m.get("source_tool", "unknown") for m in matches}),
            }
        )
    return {"risk_level": risk_from_confidence(max_confidence), "confidence_score": max_confidence, "iocs": correlated}
