from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from scrapers.cleaners.normalization import normalize_text
from scrapers.cleaners.pii import redact_value


@dataclass
class Event:
    source_id: str
    source_name: str
    source_url: str
    event_type: str
    title: str | None = None
    description: str | None = None
    country: str | None = None
    state: str | None = None
    city: str | None = None
    location_text: str | None = None
    occurred_at: str | None = None
    confidence_score: float = 0.5
    parser_name: str = "event_parser"
    fingerprint: str | None = None
    fetched_at: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "entity_type": "event",
            "source_id": self.source_id,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "event_type": normalize_text(self.event_type),
            "title": redact_value(self.title),
            "description": redact_value(self.description),
            "country": normalize_text(self.country),
            "state": normalize_text(self.state),
            "city": normalize_text(self.city),
            "location_text": redact_value(self.location_text),
            "occurred_at": self.occurred_at,
            "confidence_score": self.confidence_score,
            "parser_name": self.parser_name,
            "fingerprint": self.fingerprint,
            "fetched_at": self.fetched_at,
            "metadata": self.metadata,
        }

