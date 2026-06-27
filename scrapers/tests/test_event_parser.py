from __future__ import annotations

import json
from pathlib import Path

from scrapers.models.source import SourceConfig
from scrapers.models.source_record import SourceRecord
from scrapers.parsers.event_parser import EventParser
from scrapers.parsers.geojson_earthquake import GeoJsonEarthquakeParser


FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _source(parser: str) -> SourceConfig:
    return SourceConfig(
        id="events_fixture",
        name="Events Fixture",
        type="api_json",
        enabled=True,
        trust_tier="A",
        url="https://example.test/events",
        refresh_minutes=30,
        parser=parser,
        entity_types=["event"],
    )


def test_event_parser_maps_structured_event_json():
    payload = json.loads((FIXTURES / "events_sample.json").read_text(encoding="utf-8"))
    record = SourceRecord(
        source_id="events_fixture",
        source_name="Events Fixture",
        source_url="https://example.test/events",
        adapter_type="api_json",
        trust_tier="A",
        json_data=payload,
        raw_hash="synthetic",
    )

    parsed = EventParser().parse(record, _source("event_parser"), {"default_country": "Venezuela"})
    row = parsed["events"][0].to_sanitized_dict()

    assert row["entity_type"] == "event"
    assert row["event_type"] == "earthquake"
    assert row["city"] == "Maracay"


def test_geojson_earthquake_parser_uses_structured_features():
    payload = json.loads((FIXTURES / "geojson_earthquake_sample.json").read_text(encoding="utf-8"))
    record = SourceRecord(
        source_id="geojson_fixture",
        source_name="GeoJSON Fixture",
        source_url="https://example.test/geojson",
        adapter_type="api_json",
        trust_tier="A",
        json_data=payload,
        raw_hash="synthetic",
    )

    parsed = GeoJsonEarthquakeParser().parse(record, _source("geojson_earthquake"), {"default_country": "Venezuela"})
    row = parsed["events"][0].to_sanitized_dict()

    assert row["parser_name"] == "geojson_earthquake"
    assert row["event_type"] == "earthquake"
    assert row["metadata"]["mag"] == 4.9


def test_geojson_earthquake_parser_handles_missing_schema_controlled():
    record = SourceRecord(
        source_id="geojson_bad_fixture",
        source_name="GeoJSON Bad Fixture",
        source_url="https://example.test/geojson",
        adapter_type="api_json",
        trust_tier="A",
        json_data={"type": "FeatureCollection"},
        raw_hash="synthetic",
    )

    parsed = GeoJsonEarthquakeParser().parse(record, _source("geojson_earthquake"), {"default_country": "Venezuela"})

    assert parsed["events"] == []
    assert record.metadata["schema_warnings"] == ["geojson_earthquake: missing features list"]

