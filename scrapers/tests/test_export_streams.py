from __future__ import annotations

import json
from pathlib import Path

import yaml

from scrapers.pipelines.run_pipeline import run_pipeline


FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_pipeline_exports_all_typed_and_legacy_streams(tmp_path, monkeypatch):
    fixture_by_url = {
        "https://example.test/persons": FIXTURES / "persons_sample.json",
        "https://example.test/acopio": FIXTURES / "acopio_sample.json",
        "https://example.test/events": FIXTURES / "events_sample.json",
    }

    def fake_fetch(url):
        return fixture_by_url[url].read_text(encoding="utf-8"), "application/json"

    monkeypatch.setattr("scrapers.adapters.api_json.fetch_url", fake_fetch)
    config = {
        "project": {"event_id": "synthetic_event", "default_country": "Venezuela"},
        "dedup": {
            "person": {
                "probable_duplicate_threshold": 0.70,
                "strong_duplicate_threshold": 0.93,
                "require_human_review": True,
            }
        },
        "sources": [
            {
                "id": "persons",
                "name": "Persons",
                "type": "api_json",
                "enabled": True,
                "trust_tier": "C",
                "url": "https://example.test/persons",
                "refresh_minutes": 30,
                "parser": "person_parser",
                "entity_types": ["person"],
            },
            {
                "id": "acopio",
                "name": "Acopio",
                "type": "api_json",
                "enabled": True,
                "trust_tier": "B",
                "url": "https://example.test/acopio",
                "refresh_minutes": 30,
                "parser": "acopio_parser",
                "entity_types": ["acopio"],
            },
            {
                "id": "events",
                "name": "Events",
                "type": "api_json",
                "enabled": True,
                "trust_tier": "A",
                "url": "https://example.test/events",
                "refresh_minutes": 30,
                "parser": "event_parser",
                "entity_types": ["event"],
            },
        ],
    }
    config_path = tmp_path / "sources.synthetic.yaml"
    config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")

    summary = run_pipeline(config_path=config_path, output_dir=tmp_path / "out")

    assert summary["errors"] == []
    assert summary["persons_exported"] == 5
    assert summary["acopio_exported"] == 1
    assert summary["events_exported"] == 1
    assert summary["person_probable_duplicates"] == 1
    assert (tmp_path / "out" / "sanitized" / "documents.jsonl").exists()
    assert (tmp_path / "out" / "sanitized" / "claims.jsonl").exists()

    persons = [
        json.loads(line)
        for line in (tmp_path / "out" / "sanitized" / "persons.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert persons[1]["dedup"]["probable_duplicate"] is True
    assert persons[0]["identity_document_hmac"] is None

