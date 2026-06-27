from __future__ import annotations

from pathlib import Path

from scrapers.adapters.base import SourceAdapter, hash_payload, make_record
from scrapers.extractors.text_extractor import extract_plain_text
from scrapers.fetchers.local_file import read_local_file
from scrapers.models.source import SourceConfig


class ManualFileAdapter(SourceAdapter):
    adapter_type = "manual_file"

    def fetch(self, source: SourceConfig):
        raw = read_local_file(source.url)
        title, text = extract_plain_text(raw)
        yield make_record(
            source,
            self.adapter_type,
            title=title or Path(source.url).name,
            text=text,
            raw_hash=hash_payload(raw),
            metadata={"file_name": Path(source.url).name},
        )

