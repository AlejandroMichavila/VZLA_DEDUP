from __future__ import annotations

from scrapers.adapters.api_json import ApiJsonAdapter
from scrapers.models.source import SourceConfig


def test_api_json_preserves_structured_payload(monkeypatch):
    def fake_fetch(_url):
        return '{"features":[{"properties":{"title":"M 4.7 - Venezuela","time":1782512171931}}]}', "application/json"

    monkeypatch.setattr("scrapers.adapters.api_json.fetch_url", fake_fetch)
    source = SourceConfig(
        id="usgs",
        name="USGS",
        type="api_json",
        enabled=True,
        trust_tier="A",
        url="https://example.test/feed.json",
        refresh_minutes=30,
        parser="geojson_earthquake",
        entity_types=["event"],
    )

    record = next(iter(ApiJsonAdapter().fetch(source)))

    assert record.json_data["features"][0]["properties"]["time"] == 1782512171931
    assert record.metadata["flattened_text_is_diagnostic"] is True
    assert "features[0].properties.title" in record.text

