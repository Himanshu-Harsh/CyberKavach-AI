from __future__ import annotations

import email
import json
import os
import re
import shutil
import subprocess
import time
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from app.services.artifacts import sha256_file


@dataclass
class ToolResult:
    tool_name: str
    tool_version: str
    command_used: list[str]
    structured_output: dict[str, Any]
    raw_text: str
    output_hash: str
    duration_seconds: int
    confidence_score: float = 0.3
    ruleset_version: str | None = None
    errors: list[str] = field(default_factory=list)


def _hash_output(payload: dict[str, Any]) -> str:
    import hashlib

    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()


def hash_analysis(path: Path) -> ToolResult:
    started = time.time()
    payload = {"sha256": sha256_file(path), "size_bytes": path.stat().st_size, "filename": path.name}
    return ToolResult("hash_analysis", "builtin", [], payload, json.dumps(payload), _hash_output(payload), int(time.time() - started))


def apk_static(path: Path) -> ToolResult:
    started = time.time()
    strings: list[str] = []
    permissions: list[str] = []
    errors: list[str] = []
    try:
        with zipfile.ZipFile(path) as apk:
            names = apk.namelist()
            for name in names[:200]:
                if name.endswith((".xml", ".txt", ".json", ".properties")):
                    data = apk.read(name)[:200_000].decode("utf-8", errors="ignore")
                    strings.extend(re.findall(r"https?://[^\s\"'<>]+|[A-Za-z0-9.-]+\.[A-Za-z]{2,}", data))
                    permissions.extend(re.findall(r"android\.permission\.[A-Z0-9_]+", data))
            payload = {"archive_entries": names[:200], "permissions": sorted(set(permissions)), "strings": sorted(set(strings))[:500]}
    except Exception as exc:  # noqa: BLE001 - evidence parsing must be non-fatal
        payload = {"archive_entries": [], "permissions": [], "strings": []}
        errors.append(str(exc))
    return ToolResult("apk_static", "builtin", [], payload, json.dumps(payload), _hash_output(payload), int(time.time() - started), errors=errors)


def email_header(path: Path) -> ToolResult:
    started = time.time()
    message = email.message_from_bytes(path.read_bytes()[:2_000_000])
    headers = {k: v for k, v in message.items()}
    auth = {k: v for k, v in headers.items() if k.lower() in {"authentication-results", "received-spf", "dkim-signature", "dmarc-filter"}}
    payload = {"headers": headers, "authentication": auth}
    return ToolResult("email_header", "builtin", [], payload, json.dumps(payload), _hash_output(payload), int(time.time() - started))


def text_parser(path: Path, tool_name: str = "log_parser") -> ToolResult:
    started = time.time()
    data = path.read_bytes()[:5_000_000].decode("utf-8", errors="ignore")
    payload = {"preview": data[:5000], "line_count_sample": data.count("\n")}
    return ToolResult(tool_name, "builtin", [], payload, data, _hash_output(payload), int(time.time() - started))


def run_external(name: str, args: list[str], *, timeout: int = 120) -> ToolResult:
    started = time.time()
    binary = shutil.which(args[0])
    if not binary:
        payload = {"skipped": True, "reason": f"{args[0]} not installed"}
        return ToolResult(name, "not-installed", args, payload, json.dumps(payload), _hash_output(payload), int(time.time() - started), errors=[payload["reason"]])
    safe_args = [binary, *args[1:]]
    try:
        completed = subprocess.run(safe_args, capture_output=True, text=True, timeout=timeout, check=False)
        payload = {"returncode": completed.returncode, "stdout": completed.stdout[-100_000:], "stderr": completed.stderr[-20_000:]}
        version = "installed"
        return ToolResult(name, version, safe_args, payload, completed.stdout + completed.stderr, _hash_output(payload), int(time.time() - started))
    except Exception as exc:  # noqa: BLE001
        payload = {"error": str(exc)}
        return ToolResult(name, "error", safe_args, payload, json.dumps(payload), _hash_output(payload), int(time.time() - started), errors=[str(exc)])


def volatility3(path: Path) -> ToolResult:
    return run_external("volatility3", ["vol", "-f", str(path), "windows.pslist"], timeout=300)


def yara_scan(path: Path) -> ToolResult:
    rules = os.getenv("CK_YARA_RULES_PATH", "rules")
    return run_external("yara", ["yara", "-r", rules, str(path)], timeout=300)


def tshark_scan(path: Path) -> ToolResult:
    return run_external("tshark", ["tshark", "-r", str(path), "-T", "fields", "-e", "ip.src", "-e", "ip.dst", "-e", "dns.qry.name"], timeout=300)


def zeek_scan(path: Path) -> ToolResult:
    return run_external("zeek", ["zeek", "-r", str(path)], timeout=300)


def sleuthkit_scan(path: Path) -> ToolResult:
    return run_external("sleuthkit", ["fls", "-r", str(path)], timeout=300)


def osint_enricher(values: list[dict[str, Any]]) -> ToolResult:
    started = time.time()
    payload = {"external_enrichment": "disabled_without_configured_keys", "iocs": values}
    return ToolResult("osint_enricher", "builtin", [], payload, json.dumps(payload), _hash_output(payload), int(time.time() - started))


TOOL_MAP = {
    "hash_analysis": hash_analysis,
    "apk_static": apk_static,
    "email_header": email_header,
    "log_parser": text_parser,
    "document_static": lambda path: text_parser(path, "document_static"),
    "ioc_extractor": lambda path: text_parser(path, "ioc_extractor"),
    "volatility3": volatility3,
    "yara": yara_scan,
    "tshark": tshark_scan,
    "zeek": zeek_scan,
    "sleuthkit": sleuthkit_scan,
}
