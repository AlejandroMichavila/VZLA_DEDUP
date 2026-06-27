from __future__ import annotations

from scrapers.models.event import Event
from scrapers.models.source import SourceConfig
from scrapers.models.source_record import SourceRecord
from scrapers.parsers.base import EntityParser, empty_result


class GeoJsonEarthquakeParser(EntityParser):
    """Parse USGS-like GeoJSON FeatureCollection earthquake events.

    Expected JSON shape:
    {"type": "FeatureCollection", "features": [{"properties": {...}, "geometry": {...}}]}

    Used properties:
    title, place, time, mag, code. Geometry coordinates are copied into metadata.
    If features is absent or not a list, the parser returns no events and records a
    non-sensitive schema warning in record.metadata.
    """

    parser_name = "geojson_earthquake"

    def parse(self, record: SourceRecord, source: SourceConfig, project: dict):
        result = empty_result()
        payload = record.json_data if isinstance(record.json_data, dict) else {}
        features = payload.get("features")
        if not isinstance(features, list):
            record.metadata.setdefault("schema_warnings", []).append("geojson_earthquake: missing features list")
            return result

        for feature in features:
            props = feature.get("properties", {}) if isinstance(feature, dict) else {}
            geometry = feature.get("geometry", {}) if isinstance(feature, dict) else {}
            coords = geometry.get("coordinates") if isinstance(geometry, dict) else None
            result["events"].append(
                Event(
                    source_id=record.source_id,
                    source_name=record.source_name,
                    source_url=record.source_url,
                    event_type="earthquake",
                    title=props.get("title"),
                    description=props.get("title") or props.get("place"),
                    country=project.get("default_country"),
                    location_text=props.get("place"),
                    occurred_at=str(props.get("time")) if props.get("time") else None,
                    confidence_score=0.9,
                    parser_name=self.parser_name,
                    fetched_at=record.fetched_at,
                    metadata={
                        "mag": props.get("mag"),
                        "usgs_code": props.get("code"),
                        "coordinates": coords,
                        "raw_hash": record.raw_hash,
                    },
                )
            )
        return result
