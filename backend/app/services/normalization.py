from __future__ import annotations

import hashlib
import ipaddress
import re
from urllib.parse import urlsplit, urlunsplit

import phonenumbers


def normalize_phone(value: str) -> str:
    parsed = phonenumbers.parse(value, "IN")
    if not phonenumbers.is_possible_number(parsed):
        raise ValueError("Invalid phone number")
    return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)


def normalize_bank_account(value: str) -> str:
    cleaned = re.sub(r"[\s-]", "", value)
    if not cleaned.isdigit() or not 8 <= len(cleaned) <= 24:
        raise ValueError("Invalid bank account")
    return cleaned


def normalize_ip(value: str) -> str:
    return str(ipaddress.ip_address(value.strip()))


def normalize_hash(value: str) -> str:
    cleaned = value.strip().lower()
    if not re.fullmatch(r"[0-9a-f]{32}|[0-9a-f]{40}|[0-9a-f]{64}", cleaned):
        raise ValueError("Invalid MD5, SHA-1, or SHA-256 hash")
    return cleaned


def normalize_domain(value: str) -> str:
    domain = value.strip().rstrip(".").lower().encode("idna").decode("ascii")
    if not re.fullmatch(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", domain):
        raise ValueError("Invalid domain")
    return domain


def normalize_url(value: str) -> str:
    parts = urlsplit(value.strip())
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("Invalid HTTP(S) URL")
    host = normalize_domain(parts.hostname)
    netloc = host if parts.port is None else f"{host}:{parts.port}"
    return urlunsplit((parts.scheme.lower(), netloc, parts.path or "/", parts.query, ""))


def normalize_email(value: str) -> str:
    local, separator, domain = value.strip().partition("@")
    if not separator or not local:
        raise ValueError("Invalid email address")
    return f"{local.lower()}@{normalize_domain(domain)}"


def normalize_entity(entity_type: str, value: str) -> str:
    handlers = {
        "PHONE": normalize_phone,
        "BANK_ACCOUNT": normalize_bank_account,
        "IP": normalize_ip,
        "EMAIL": normalize_email,
        "URL": normalize_url,
        "DOMAIN": normalize_domain,
        "FILE_HASH": normalize_hash,
        "IMEI": lambda v: re.sub(r"\D", "", v),
    }
    if entity_type not in handlers:
        raise ValueError(f"Unsupported entity type: {entity_type}")
    result = handlers[entity_type](value)
    if entity_type == "IMEI" and len(result) not in {14, 15, 16}:
        raise ValueError("Invalid IMEI")
    return result


def duplicate_fingerprint(crime_type: str, phone: str, narrative: str) -> str:
    material = f"{crime_type.strip().lower()}|{normalize_phone(phone)}|{' '.join(narrative.lower().split())}"
    return hashlib.sha256(material.encode()).hexdigest()
