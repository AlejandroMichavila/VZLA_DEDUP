from __future__ import annotations

from typing import Any

from scrapers.models.event import Event
from scrapers.models.source import SourceConfig
from scrapers.models.source_record import SourceRecord
from scrapers.parsers.base import EntityParser, empty_result


class EventParser(EntityParser):
    """Parse generic event records from JSON mappings or text fallback.

    Expected JSON fields, with Spanish aliases accepted:
    event_type/type/claim_type, title/titulo/name, description/descripcion/summary/text,
    country/pais, state/estado, city/ciudad/municipio, location/location_text/ubicacion,
    occurred_at/date/fecha/time. Missing fields are exported as null by the Event model.
    """

    parser_name = "event_parser"

    def parse(self, record: SourceRecord, source: SourceConfig, project: dict):
        result = empty_result()
        for item in _iter_items(record.json_data):
            event = _event_from_mapping(item, record, project, self.parser_name)
            if event.description or event.title:
                result["events"].append(event)

        if not result["events"] and record.text:
            result["events"].append(
                Event(
                    source_id=record.source_id,
                    source_name=record.source_name,
                    source_url=record.source_url,
                    event_type="situation.report",
                    title=record.title,
                    description=record.text[:800],
                    country=project.get("default_country"),
                    confidence_score=0.5,
                    parser_name=self.parser_name,
                    fetched_at=record.fetched_at,
                    metadata={"raw_hash": record.raw_hash, "text_fallback": True},
                )
            )
        return result


def _iter_items(payload: Any):
    if isinstance(payload, list):
        yield from payload
    elif isinstance(payload, dict):
        for key in ("events", "data", "results", "items"):
            value = payload.get(key)
            if isinstance(value, list):
                yield from value
                return
        yield payload


def _pick(mapping: dict, *names: str):
    for name in names:
        if mapping.get(name) not in (None, ""):
            return mapping[name]
    return None


def _event_from_mapping(item: Any, record: SourceRecord, project: dict, parser_name: str) -> Event:
    mapping = item if isinstance(item, dict) else {}
    return Event(
        source_id=record.source_id,
        source_name=record.source_name,
        source_url=record.source_url,
        event_type=_pick(mapping, "event_type", "type", "claim_type") or "situation.report",
        title=_pick(mapping, "title", "titulo", "name"),
        description=_pick(mapping, "description", "descripcion", "summary", "text"),
        country=_pick(mapping, "country", "pais") or project.get("default_country"),
        state=_pick(mapping, "state", "estado"),
        city=_pick(mapping, "city", "ciudad", "municipio"),
        location_text=_pick(mapping, "location", "location_text", "ubicacion"),
        occurred_at=_pick(mapping, "occurred_at", "date", "fecha", "time"),
        confidence_score=0.7,
        parser_name=parser_name,
        fetched_at=record.fetched_at,
        metadata={"raw_hash": record.raw_hash},
    )
