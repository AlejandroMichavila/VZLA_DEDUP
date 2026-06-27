from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from scrapers.models.source import SourceConfig
from scrapers.models.source_record import SourceRecord


class ParserResult(dict):
    persons: list[Any]
    acopio: list[Any]
    events: list[Any]


def empty_result() -> dict[str, list[Any]]:
    return {"persons": [], "acopio": [], "events": []}


class EntityParser(ABC):
    parser_name: str

    @abstractmethod
    def parse(self, record: SourceRecord, source: SourceConfig, project: dict) -> dict[str, list[Any]]:
        raise NotImplementedError

