from __future__ import annotations

from pathlib import Path
from typing import Iterable

from scrapers.outputs.jsonl_writer import write_json, write_jsonl


def export_stream(path: Path, rows: Iterable[dict]) -> int:
    return write_jsonl(path, rows)


def export_summary(path: Path, summary: dict) -> None:
    write_json(path, summary)
