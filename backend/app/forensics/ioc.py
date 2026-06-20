from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable


IP_RE = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")
URL_RE = re.compile(r"https?://[^\s\"'<>]+", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
HASH_RE = re.compile(r"\b(?:[a-fA-F0-9]{32}|[a-fA-F0-9]{40}|[a-fA-F0-9]{64})\b")
DOMAIN_RE = re.compile(r"\b(?:[a-zA-Z0-9-]+\.)+(?:com|net|org|in|io|co|ru|cn|xyz|top|info|biz)\b")


@dataclass(frozen=True)
class ExtractedIOC:
    ioc_type: str
    ioc_value: str
    source_tool: str


def _unique(values: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for value in values:
        cleaned = value.strip().strip(".,;)")
        key = cleaned.lower()
        if key and key not in seen:
            seen.add(key)
            ordered.append(cleaned)
    return ordered


def extract_iocs(text: str, *, source_tool: str) -> list[ExtractedIOC]:
    items: list[ExtractedIOC] = []
    for value in _unique(URL_RE.findall(text)):
        items.append(ExtractedIOC("URL", value, source_tool))
    for value in _unique(EMAIL_RE.findall(text)):
        items.append(ExtractedIOC("EMAIL", value.lower(), source_tool))
    for value in _unique(IP_RE.findall(text)):
        items.append(ExtractedIOC("IP", value, source_tool))
    for value in _unique(HASH_RE.findall(text)):
        items.append(ExtractedIOC("FILE_HASH", value.lower(), source_tool))
    url_domains = {re.sub(r"^https?://", "", url, flags=re.I).split("/")[0].lower() for url in URL_RE.findall(text)}
    for value in _unique(DOMAIN_RE.findall(text)):
        if value.lower() not in url_domains:
            items.append(ExtractedIOC("DOMAIN", value.lower(), source_tool))
    return items
