from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class SourceRecord:
    source_id: str
    source_name: str
    source_url: str
    adapter_type: str
    trust_tier: str
    title: str | None = None
    text: str = ""
    json_data: Any | None = None
    raw_hash: str | None = None
    fetched_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    published_at: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

