from __future__ import annotations

import hashlib
from abc import ABC, abstractmethod
from typing import Iterable

from scrapers.models.source import SourceConfig
from scrapers.models.source_record import SourceRecord


def hash_payload(value: str | bytes) -> str:
    data = value if isinstance(value, bytes) else value.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


class SourceAdapter(ABC):
    adapter_type: str

    @abstractmethod
    def fetch(self, source: SourceConfig) -> Iterable[SourceRecord]:
        raise NotImplementedError


def make_record(
    source: SourceConfig,
    adapter_type: str,
    title: str | None = None,
    text: str = "",
    json_data=None,
    raw_hash: str | None = None,
    metadata: dict | None = None,
) -> SourceRecord:
    return SourceRecord(
        source_id=source.id,
        source_name=source.name,
        source_url=source.url,
        adapter_type=adapter_type,
        trust_tier=source.trust_tier,
        title=title,
        text=text,
        json_data=json_data,
        raw_hash=raw_hash or hash_payload(text),
        metadata=metadata or {},
    )

