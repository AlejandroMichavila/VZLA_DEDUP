from __future__ import annotations

from xml.etree import ElementTree

from scrapers.adapters.base import SourceAdapter, hash_payload, make_record
from scrapers.fetchers.http_client import fetch_url
from scrapers.models.source import SourceConfig


class RssAdapter(SourceAdapter):
    adapter_type = "rss"

    def fetch(self, source: SourceConfig):
        raw, content_type = fetch_url(source.url)
        root = ElementTree.fromstring(raw)
        for item in root.findall(".//item"):
            title = item.findtext("title")
            description = item.findtext("description") or ""
            link = item.findtext("link") or source.url
            record_source = source
            record_source.url = link
            yield make_record(
                record_source,
                self.adapter_type,
                title=title,
                text=f"{title or ''}\n{description}".strip(),
                raw_hash=hash_payload(f"{title}|{description}|{link}"),
                metadata={"content_type": content_type},
            )

