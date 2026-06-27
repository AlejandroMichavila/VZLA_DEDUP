from __future__ import annotations

from scrapers.adapters.api_json import ApiJsonAdapter
from scrapers.adapters.html_dynamic import HtmlDynamicAdapter
from scrapers.adapters.html_static import HtmlStaticAdapter
from scrapers.adapters.manual_file import ManualFileAdapter
from scrapers.adapters.pdf_manual import PdfManualAdapter
from scrapers.adapters.rss import RssAdapter


ADAPTERS = {
    "api_json": ApiJsonAdapter(),
    "html_dynamic": HtmlDynamicAdapter(),
    "html_static": HtmlStaticAdapter(),
    "manual_file": ManualFileAdapter(),
    "pdf_manual": PdfManualAdapter(),
    "rss": RssAdapter(),
}


def get_adapter(source_type: str):
    try:
        return ADAPTERS[source_type]
    except KeyError as exc:
        raise ValueError(f"Tipo no soportado: {source_type}") from exc
