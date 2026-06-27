from __future__ import annotations

from bs4 import BeautifulSoup

from scrapers.adapters.base import SourceAdapter, hash_payload, make_record
from scrapers.fetchers.http_client import fetch_url
from scrapers.models.source import SourceConfig


class HtmlStaticAdapter(SourceAdapter):
    adapter_type = "html_static"

    def fetch(self, source: SourceConfig):
        raw, content_type = fetch_url(source.url)
        soup = BeautifulSoup(raw, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        title = soup.title.get_text(" ", strip=True) if soup.title else None
        text = soup.get_text("\n", strip=True)
        yield make_record(
            source,
            self.adapter_type,
            title=title,
            text=text,
            raw_hash=hash_payload(raw),
            metadata={"content_type": content_type},
        )

