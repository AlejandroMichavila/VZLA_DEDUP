from __future__ import annotations

from pathlib import Path

import yaml


SUPPORTED_TYPES = {"html_static", "html_dynamic", "api_json", "rss", "pdf_manual", "manual_file"}
SUPPORTED_ENTITY_TYPES = {"person", "acopio", "event"}
REQUIRED_SOURCE_FIELDS = {
    "id",
    "name",
    "type",
    "enabled",
    "trust_tier",
    "url",
    "refresh_minutes",
}


def validate_sources_config(config_path: Path) -> dict:
    payload = yaml.safe_load(config_path.read_text(encoding="utf-8"))

    if not isinstance(payload, dict):
        raise ValueError("El YAML debe ser un objeto.")

    if "sources" not in payload or not isinstance(payload["sources"], list):
        raise ValueError("El YAML debe tener una lista top-level 'sources'.")

    for idx, source in enumerate(payload["sources"]):
        if not isinstance(source, dict):
            raise ValueError(f"source #{idx} debe ser un objeto.")

        missing = REQUIRED_SOURCE_FIELDS - set(source)
        if missing:
            raise ValueError(f"source #{idx} tiene campos faltantes: {sorted(missing)}")

        if source["type"] not in SUPPORTED_TYPES:
            raise ValueError(f"source #{idx} usa type no soportado: {source['type']}")

        if source["trust_tier"] not in {"A", "B", "C", "D", "E"}:
            raise ValueError(f"source #{idx} usa trust_tier inválido: {source['trust_tier']}")

        if "entity_types" in source:
            if not isinstance(source["entity_types"], list):
                raise ValueError(f"source #{idx} entity_types debe ser lista.")
            unknown = set(source["entity_types"]) - SUPPORTED_ENTITY_TYPES
            if unknown:
                raise ValueError(f"source #{idx} entity_types inválidos: {sorted(unknown)}")

    return payload
