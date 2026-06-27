from __future__ import annotations

import json

from scrapers.pipelines.run_pipeline import run_pipeline


def test_demo_pipeline_generates_typed_streams(tmp_path):
    summary = run_pipeline(
        config_path="scrapers/config/sources.demo.yaml",
        output_dir=tmp_path,
    )

    assert summary["errors"] == []
    assert summary["events_exported"] >= 1
    assert (tmp_path / "sanitized" / "persons.jsonl").exists()
    assert (tmp_path / "sanitized" / "acopio.jsonl").exists()
    assert (tmp_path / "sanitized" / "events.jsonl").exists()

    first_event = json.loads((tmp_path / "sanitized" / "events.jsonl").read_text().splitlines()[0])
    assert first_event["entity_type"] == "event"
    assert first_event["parser_name"] == "generic_text_parser"
