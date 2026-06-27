from __future__ import annotations

import json
from pathlib import Path

from scrapers.models.source import SourceConfig
from scrapers.models.source_record import SourceRecord
from scrapers.parsers.person_parser import PersonParser


FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_person_parser_maps_structured_json_and_exports_nulls():
    payload = json.loads((FIXTURES / "persons_sample.json").read_text(encoding="utf-8"))
    record = SourceRecord(
        source_id="people_fixture",
        source_name="People Fixture",
        source_url="https://example.test/people",
        adapter_type="api_json",
        trust_tier="C",
        json_data=payload,
        raw_hash="synthetic",
    )
    source = SourceConfig(
        id="people_fixture",
        name="People Fixture",
        type="api_json",
        enabled=True,
        trust_tier="C",
        url=record.source_url,
        refresh_minutes=30,
        parser="person_parser",
        entity_types=["person"],
    )

    parsed = PersonParser().parse(record, source, {"default_country": "Venezuela"})
    rows = [person.to_sanitized_dict() for person in parsed["persons"]]

    assert len(rows) == 5
    assert rows[0]["name"] == "Ana Valentina Rios"
    assert rows[0]["status"] == "missing"
    assert rows[0]["identity_document_hmac"] is None
    assert rows[0]["phone_hmac"] is None
    assert rows[0]["email_hmac"] is None

