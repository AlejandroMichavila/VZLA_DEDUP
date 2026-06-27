from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from scrapers.cleaners.normalization import normalize_text
from scrapers.cleaners.pii import redact_value, token_or_redaction


@dataclass
class AcopioCenter:
    source_id: str
    source_name: str
    source_url: str
    name: str | None = None
    state: str | None = None
    city: str | None = None
    address_area: str | None = None
    needs: list[str] = field(default_factory=list)
    schedule: str | None = None
    contact_phone: str | None = None
    contact_email: str | None = None
    confidence_score: float = 0.5
    parser_name: str = "acopio_parser"
    fetched_at: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "entity_type": "acopio",
            "source_id": self.source_id,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "name": redact_value(self.name),
            "state": normalize_text(self.state),
            "city": normalize_text(self.city),
            "address_area": redact_value(self.address_area),
            "needs": [redact_value(need) for need in self.needs],
            "schedule": redact_value(self.schedule),
            "contact_phone_hmac": token_or_redaction(self.contact_phone, "PII_HMAC_SECRET", "PHONE"),
            "contact_email_hmac": token_or_redaction(self.contact_email, "PII_HMAC_SECRET", "EMAIL"),
            "confidence_score": self.confidence_score,
            "parser_name": self.parser_name,
            "fetched_at": self.fetched_at,
            "metadata": self.metadata,
        }

