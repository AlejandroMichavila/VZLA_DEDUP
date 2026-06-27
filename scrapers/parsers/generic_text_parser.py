from __future__ import annotations

import re

from scrapers.extractors.claim_extractor import extract_claim_candidates
from scrapers.models.document import Document
from scrapers.models.event import Event
from scrapers.models.source import SourceConfig
from scrapers.models.source_record import SourceRecord
from scrapers.parsers.base import EntityParser, empty_result
from scrapers.sanitizers.pii_redactor import redact_pii


class GenericTextParser(EntityParser):
    """Fallback parser for unstructured text.

    It emits low-confidence Event records from claim candidates. It should be used
    only when a source has no stable schema-specific parser yet.
    """

    parser_name = "generic_text_parser"

    def parse(self, record: SourceRecord, source: SourceConfig, project: dict):
        result = empty_result()
        text = redact_pii(record.text or "")
        document = Document(
            source_id=record.source_id,
            source_name=record.source_name,
            source_url=record.source_url,
            title=record.title,
            text=text,
            raw_hash=record.raw_hash or "",
            trust_tier=record.trust_tier,
            fetched_at=record.fetched_at,
            metadata=record.metadata,
        )
        candidates = extract_claim_candidates(
            document,
            event_id=project.get("event_id", "unknown_event"),
            default_country=project.get("default_country"),
        )
        for candidate in candidates:
            result["events"].append(
                Event(
                    source_id=record.source_id,
                    source_name=record.source_name,
                    source_url=record.source_url,
                    event_type=candidate["claim_type"],
                    title=record.title,
                    description=candidate["description"],
                    country=project.get("default_country"),
                    location_text=candidate.get("location_text") or _guess_location(text),
                    confidence_score=0.35,
                    parser_name=self.parser_name,
                    fetched_at=record.fetched_at,
                    metadata={"fallback": True, "raw_hash": record.raw_hash},
                )
            )
        if not candidates and text:
            result["events"].append(
                Event(
                    source_id=record.source_id,
                    source_name=record.source_name,
                    source_url=record.source_url,
                    event_type="situation.report",
                    title=record.title,
                    description=text[:600],
                    country=project.get("default_country"),
                    location_text=_guess_location(text),
                    confidence_score=0.25,
                    parser_name=self.parser_name,
                    fetched_at=record.fetched_at,
                    metadata={"fallback": True, "raw_hash": record.raw_hash},
                )
            )
        return result


def _guess_location(text: str) -> str | None:
    match = re.search(r"\b(Venezuela|Caracas|Maracaibo|Valencia|Barquisimeto|Maracay)\b", text, re.I)
    return match.group(1) if match else None
