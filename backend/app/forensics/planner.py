from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ToolStep:
    tool: str
    purpose: str
    enabled: bool = True

    def as_dict(self) -> dict[str, Any]:
        return {"tool": self.tool, "purpose": self.purpose, "enabled": self.enabled}


BASE_STEP = ToolStep("hash_analysis", "Compute cryptographic hashes and artifact metadata")


PLANS: dict[str, list[ToolStep]] = {
    "memory_dump": [
        BASE_STEP,
        ToolStep("volatility3", "Enumerate processes, network connections, DLLs and suspicious memory artefacts"),
        ToolStep("yara", "Scan memory with malware and suspicious-behaviour rules"),
        ToolStep("ioc_extractor", "Extract IPs, domains, URLs, e-mails and hashes from tool output"),
        ToolStep("osint_enricher", "Enrich extracted IOCs using configured intelligence keys"),
    ],
    "disk_image": [
        BASE_STEP,
        ToolStep("sleuthkit", "List filesystem artefacts and recover notable timelines"),
        ToolStep("yara", "Scan files for malware indicators"),
        ToolStep("ioc_extractor", "Extract IOCs from recovered metadata and scan output"),
    ],
    "apk": [
        BASE_STEP,
        ToolStep("apk_static", "Extract permissions, package metadata, certificates and embedded endpoints"),
        ToolStep("yara", "Scan APK payload for suspicious strings"),
        ToolStep("ioc_extractor", "Extract embedded domains, IPs, URLs and hashes"),
    ],
    "network_capture": [
        BASE_STEP,
        ToolStep("tshark", "Extract sessions, DNS queries, HTTP hosts and TLS SNI"),
        ToolStep("zeek", "Generate connection and DNS logs when Zeek is available"),
        ToolStep("ioc_extractor", "Extract network IOCs from packet-analysis output"),
        ToolStep("osint_enricher", "Enrich network IOCs"),
    ],
    "log_file": [
        BASE_STEP,
        ToolStep("log_parser", "Parse timestamps, source IPs, URLs and authentication events"),
        ToolStep("ioc_extractor", "Extract IOCs from logs"),
    ],
    "email_artifact": [
        BASE_STEP,
        ToolStep("email_header", "Parse SPF, DKIM, DMARC, Received headers and sender infrastructure"),
        ToolStep("ioc_extractor", "Extract links, senders, domains and IP addresses"),
        ToolStep("osint_enricher", "Enrich sender infrastructure"),
    ],
    "document": [
        BASE_STEP,
        ToolStep("document_static", "Extract document metadata and embedded indicators"),
        ToolStep("yara", "Scan document bytes for suspicious rules"),
        ToolStep("ioc_extractor", "Extract links, e-mails, domains and hashes"),
    ],
    "hash_or_binary": [
        BASE_STEP,
        ToolStep("yara", "Scan unknown binary with malware rules"),
        ToolStep("ioc_extractor", "Extract indicators from byte strings and scan output"),
    ],
}


def build_plan(artifact_type: str, prompt: str, *, external_calls_enabled: bool = True) -> dict[str, Any]:
    steps = [step.as_dict() for step in PLANS.get(artifact_type, PLANS["hash_or_binary"])]
    if not external_calls_enabled:
        for step in steps:
            if step["tool"] in {"osint_enricher", "virustotal"}:
                step["enabled"] = False
    return {
        "artifact_type": artifact_type,
        "officer_prompt": prompt,
        "steps": steps,
        "planner": "ForensIQ deterministic planner",
        "requires_senior_review": True,
    }
