from __future__ import annotations

from typing import Any

from scrapers.validators.quality import assert_sanitized


def assert_entity_sanitized(row: dict[str, Any]) -> bool:
    return assert_sanitized(_walk_strings(row))


def _walk_strings(value: Any) -> str:
    if isinstance(value, dict):
        return "\n".join(_walk_strings(v) for v in value.values())
    if isinstance(value, list):
        return "\n".join(_walk_strings(v) for v in value)
    if isinstance(value, str):
        return value
    return ""

