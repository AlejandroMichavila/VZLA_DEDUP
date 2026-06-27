from __future__ import annotations

import re
from typing import Any

from scrapers.models.person import Person
from scrapers.models.person_note import PersonNote
from scrapers.models.source import SourceConfig
from scrapers.models.source_record import SourceRecord
from scrapers.parsers.base import EntityParser, empty_result


class PersonParser(EntityParser):
    """Parse person records from JSON mappings or conservative text fallback.

    Expected JSON fields, with Spanish aliases accepted:
    name/nombre/full_name, age/edad, age_range/rango_edad, gender/genero/sexo,
    status/estado/condition/situacion, state/estado_region, city/ciudad/municipio,
    location/ubicacion, identity_document/cedula/dni/rut/ci, phone/telefono,
    email/correo, note/notes/description/observations.
    Missing fields are exported as null by the Person model.
    """

    parser_name = "person_parser"

    def parse(self, record: SourceRecord, source: SourceConfig, project: dict):
        result = empty_result()
        for item in _iter_items(record.json_data):
            person = _person_from_mapping(item, record, self.parser_name)
            if person.name or person.identity_document or person.phone:
                result["persons"].append(person)

        if not result["persons"] and record.text:
            person = _person_from_text(record, self.parser_name)
            if person:
                result["persons"].append(person)
        return result


def _iter_items(payload: Any):
    if isinstance(payload, list):
        yield from payload
    elif isinstance(payload, dict):
        for key in ("persons", "people", "data", "results", "items"):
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


def _person_from_mapping(item: Any, record: SourceRecord, parser_name: str) -> Person:
    mapping = item if isinstance(item, dict) else {}
    note = _pick(mapping, "note", "notes", "description", "observations")
    notes = [PersonNote("source_note", str(note), confidence=0.6)] if note else []
    return Person(
        source_id=record.source_id,
        source_name=record.source_name,
        source_url=record.source_url,
        name=_pick(mapping, "name", "nombre", "full_name", "nombre_completo"),
        age=_safe_int(_pick(mapping, "age", "edad")),
        age_range=_pick(mapping, "age_range", "rango_edad"),
        gender=_pick(mapping, "gender", "genero", "sexo"),
        status=_pick(mapping, "status", "estado", "condition", "situacion"),
        state=_pick(mapping, "state", "estado_region", "province"),
        city=_pick(mapping, "city", "ciudad", "municipio"),
        location_text=_pick(mapping, "location", "ubicacion", "location_text"),
        identity_document=_pick(mapping, "identity_document", "cedula", "cédula", "dni", "rut", "ci"),
        phone=_pick(mapping, "phone", "telefono", "teléfono", "whatsapp", "contact"),
        email=_pick(mapping, "email", "correo"),
        notes=notes,
        confidence_score=0.7,
        parser_name=parser_name,
        fetched_at=record.fetched_at,
        metadata={"raw_hash": record.raw_hash},
    )


def _person_from_text(record: SourceRecord, parser_name: str) -> Person | None:
    text = record.text
    name_match = re.search(r"(?:nombre|persona)\s*[:#-]\s*([A-ZÁÉÍÓÚÑ][^\n,;]{3,80})", text, re.I)
    doc_match = re.search(r"\b(?:CI|C[ÉE]DULA|DNI|RUT)\s*[:#-]?\s*([VEJG]?-?\s*\d{6,10})", text, re.I)
    phone_match = re.search(r"(?:tel[eé]fono|tlf|whatsapp|contacto)\s*[:#-]?\s*([+\d][\d\s().-]{7,}\d)", text, re.I)
    if not (name_match or doc_match or phone_match):
        return None
    return Person(
        source_id=record.source_id,
        source_name=record.source_name,
        source_url=record.source_url,
        name=name_match.group(1).strip() if name_match else None,
        identity_document=doc_match.group(1).strip() if doc_match else None,
        phone=phone_match.group(1).strip() if phone_match else None,
        notes=[PersonNote("source_excerpt", text[:500], confidence=0.3)],
        confidence_score=0.45,
        parser_name=parser_name,
        fetched_at=record.fetched_at,
        metadata={"raw_hash": record.raw_hash, "text_fallback": True},
    )


def _safe_int(value) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
