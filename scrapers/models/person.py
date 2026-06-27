from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from scrapers.cleaners.normalization import normalize_name, normalize_text
from scrapers.cleaners.pii import redact_value, token_or_redaction
from scrapers.models.person_note import PersonNote
from scrapers.models.photo import Photo


@dataclass
class Person:
    source_id: str
    source_name: str
    source_url: str
    name: str | None = None
    age: int | None = None
    age_range: str | None = None
    gender: str | None = None
    status: str | None = None
    state: str | None = None
    city: str | None = None
    location_text: str | None = None
    notes: list[PersonNote] = field(default_factory=list)
    photos: list[Photo] = field(default_factory=list)
    identity_document: str | None = None
    phone: str | None = None
    email: str | None = None
    confidence_score: float = 0.4
    parser_name: str = "generic_text_parser"
    fetched_at: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_sanitized_dict(self) -> dict[str, Any]:
        identity_token = token_or_redaction(self.identity_document, "PII_HMAC_SECRET", "IDENTITY_DOCUMENT")
        phone_token = token_or_redaction(self.phone, "PII_HMAC_SECRET", "PHONE")
        return {
            "entity_type": "person",
            "source_id": self.source_id,
            "source_name": self.source_name,
            "source_url": self.source_url,
            "name": normalize_name(redact_value(self.name)),
            "age": self.age,
            "age_range": normalize_text(self.age_range),
            "gender": normalize_text(self.gender),
            "status": normalize_text(self.status),
            "state": normalize_text(self.state),
            "city": normalize_text(self.city),
            "location_text": redact_value(self.location_text),
            "identity_document_hmac": identity_token,
            "phone_hmac": phone_token,
            "email_hmac": token_or_redaction(self.email, "PII_HMAC_SECRET", "EMAIL"),
            "notes": [
                {
                    "note_type": note.note_type,
                    "text": redact_value(note.text),
                    "confidence": note.confidence,
                }
                for note in self.notes
            ],
            "photos": [photo.__dict__ for photo in self.photos],
            "confidence_score": self.confidence_score,
            "parser_name": self.parser_name,
            "fetched_at": self.fetched_at,
            "metadata": self.metadata,
        }

