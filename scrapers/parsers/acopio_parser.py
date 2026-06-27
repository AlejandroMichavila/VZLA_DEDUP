from __future__ import annotations

import re
from typing import Any

from scrapers.models.acopio_center import AcopioCenter
from scrapers.models.source import SourceConfig
from scrapers.models.source_record import SourceRecord
from scrapers.parsers.base import EntityParser, empty_result


class AcopioParser(EntityParser):
    """Parse acopio centers from JSON mappings or conservative text fallback.

    Expected JSON fields, with Spanish aliases accepted:
    name/nombre/center/centro, state/estado, city/ciudad/municipio,
    address_area/zona/address/direccion, needs/necesidades/items_needed/recibe,
    schedule/horario, phone/telefono/whatsapp, email/correo.
    Missing fields are exported as null by the AcopioCenter model.
    """

    parser_name = "acopio_parser"

    def parse(self, record: SourceRecord, source: SourceConfig, project: dict):
        result = empty_result()
        for item in _iter_items(record.json_data):
            center = _center_from_mapping(item, record, self.parser_name)
            if center.name or center.needs:
                result["acopio"].append(center)
        if not result["acopio"] and re.search(r"\b(acopio|donaci[oó]n|centro de ayuda)\b", record.text or "", re.I):
            result["acopio"].append(
                AcopioCenter(
                    source_id=record.source_id,
                    source_name=record.source_name,
                    source_url=record.source_url,
                    name=record.title or "Centro de acopio",
                    needs=_guess_needs(record.text),
                    confidence_score=0.4,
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
        for key in ("acopio", "centers", "centros", "data", "items", "results"):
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


def _center_from_mapping(item: Any, record: SourceRecord, parser_name: str) -> AcopioCenter:
    mapping = item if isinstance(item, dict) else {}
    needs = _pick(mapping, "needs", "necesidades", "items_needed", "recibe") or []
    if isinstance(needs, str):
        needs = [part.strip() for part in re.split(r"[,;/]", needs) if part.strip()]
    return AcopioCenter(
        source_id=record.source_id,
        source_name=record.source_name,
        source_url=record.source_url,
        name=_pick(mapping, "name", "nombre", "center", "centro"),
        state=_pick(mapping, "state", "estado"),
        city=_pick(mapping, "city", "ciudad", "municipio"),
        address_area=_pick(mapping, "address_area", "zona", "address", "direccion", "dirección"),
        needs=list(needs),
        schedule=_pick(mapping, "schedule", "horario"),
        contact_phone=_pick(mapping, "phone", "telefono", "teléfono", "whatsapp"),
        contact_email=_pick(mapping, "email", "correo"),
        confidence_score=0.7,
        parser_name=parser_name,
        fetched_at=record.fetched_at,
        metadata={"raw_hash": record.raw_hash},
    )


def _guess_needs(text: str | None) -> list[str]:
    found = []
    for word in ("agua", "alimentos", "medicinas", "ropa", "colchones"):
        if text and re.search(rf"\b{word}\b", text, re.I):
            found.append(word)
    return found
