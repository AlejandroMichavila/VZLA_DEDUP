from __future__ import annotations

from bs4 import BeautifulSoup

from scrapers.adapters.base import SourceAdapter, hash_payload, make_record
from scrapers.models.source import SourceConfig


class HtmlDynamicAdapter(SourceAdapter):
    adapter_type = "html_dynamic"

    def fetch(self, source: SourceConfig):
        try:
            from playwright.sync_api import sync_playwright  # type: ignore
        except Exception as exc:
            raise RuntimeError("html_dynamic requiere playwright instalado") from exc

        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(source.url, wait_until="networkidle", timeout=30000)
            raw = page.content()
            browser.close()

        soup = BeautifulSoup(raw, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        title = soup.title.get_text(" ", strip=True) if soup.title else None
        yield make_record(
            source,
            self.adapter_type,
            title=title,
            text=soup.get_text("\n", strip=True),
            raw_hash=hash_payload(raw),
            metadata={"dynamic": True},
        )

