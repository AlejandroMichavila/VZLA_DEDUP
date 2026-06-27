from __future__ import annotations

import json
from pathlib import Path

from scrapers.models.source import SourceConfig
from scrapers.models.source_record import SourceRecord
from scrapers.parsers.acopio_parser import AcopioParser


FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_acopio_parser_maps_active_center_without_sensitive_contact():
    payload = json.loads((FIXTURES / "acopio_sample.json").read_text(encoding="utf-8"))
    record = SourceRecord(
        source_id="acopio_fixture",
        source_name="Acopio Fixture",
        source_url="https://example.test/acopio",
        adapter_type="api_json",
        trust_tier="B",
        json_data=payload,
        raw_hash="synthetic",
    )
    source = SourceConfig(
        id="acopio_fixture",
        name="Acopio Fixture",
        type="api_json",
        enabled=True,
        trust_tier="B",
        url=record.source_url,
        refresh_minutes=30,
        parser="acopio_parser",
        entity_types=["acopio"],
    )

    parsed = AcopioParser().parse(record, source, {"default_country": "Venezuela"})
    row = parsed["acopio"][0].to_sanitized_dict()

    assert row["name"] == "Centro Solidario Norte"
    assert row["needs"] == ["agua", "alimentos", "medicinas"]
    assert row["contact_phone_hmac"] is None
    assert row["contact_email_hmac"] is None

