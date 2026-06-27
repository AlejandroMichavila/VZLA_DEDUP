from __future__ import annotations

import json
from typing import Any

from scrapers.adapters.base import SourceAdapter, hash_payload, make_record
from scrapers.fetchers.http_client import fetch_url
from scrapers.models.source import SourceConfig


def flatten_json_for_diagnostics(obj: Any, prefix: str = "") -> list[str]:
    lines: list[str] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            next_prefix = f"{prefix}.{key}" if prefix else str(key)
            lines.extend(flatten_json_for_diagnostics(value, next_prefix))
    elif isinstance(obj, list):
        for idx, value in enumerate(obj[:100]):
            lines.extend(flatten_json_for_diagnostics(value, f"{prefix}[{idx}]"))
    else:
        value = str(obj)
        if value and value.lower() != "none":
            lines.append(f"{prefix}: {value}")
    return lines


class ApiJsonAdapter(SourceAdapter):
    adapter_type = "api_json"

    def fetch(self, source: SourceConfig):
        raw, content_type = fetch_url(source.url)
        payload = json.loads(raw)
        title = None
        if isinstance(payload, dict):
            title = payload.get("title") or payload.get("name") or payload.get("id")
        yield make_record(
            source,
            self.adapter_type,
            title=str(title) if title else None,
            text="\n".join(flatten_json_for_diagnostics(payload)),
            json_data=payload,
            raw_hash=hash_payload(raw),
            metadata={
                "content_type": content_type,
                "json_root_type": type(payload).__name__,
                "flattened_text_is_diagnostic": True,
            },
        )

