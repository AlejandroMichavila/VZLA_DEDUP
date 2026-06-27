from __future__ import annotations

import re
import unicodedata


def normalize_text(value: str | None) -> str | None:
    if value is None:
        return None
    text = " ".join(str(value).strip().split())
    return text or None


def strip_accents(value: str | None) -> str:
    if not value:
        return ""
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch))


def normalize_name(value: str | None) -> str | None:
    text = normalize_text(value)
    if not text:
        return None
    return re.sub(r"\s+", " ", text).title()


def normalized_key(value: str | None) -> str:
    return re.sub(r"[^a-z0-9]+", " ", strip_accents(value).lower()).strip()

