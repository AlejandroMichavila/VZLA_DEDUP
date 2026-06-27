from __future__ import annotations

from pathlib import Path

from scrapers.adapters.base import SourceAdapter, hash_payload, make_record
from scrapers.models.source import SourceConfig


class PdfManualAdapter(SourceAdapter):
    adapter_type = "pdf_manual"

    def fetch(self, source: SourceConfig):
        try:
            import pdfplumber  # type: ignore
        except Exception as exc:
            raise RuntimeError("pdf_manual requiere pdfplumber instalado") from exc

        path = Path(source.url)
        with pdfplumber.open(path) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)

        yield make_record(
            source,
            self.adapter_type,
            title=path.name,
            text=text,
            raw_hash=hash_payload(path.read_bytes()),
            metadata={"file_name": path.name},
        )

