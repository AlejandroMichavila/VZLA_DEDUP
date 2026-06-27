from __future__ import annotations

from pathlib import Path

from scrapers.pipelines.scraping_pipeline import run_scraping_pipeline


def run_pipeline(
    config_path: Path,
    output_dir: Path,
    limit: int | None = None,
    keep_raw: bool = False,
) -> dict:
    return run_scraping_pipeline(config_path, output_dir, limit=limit, keep_raw=keep_raw)
