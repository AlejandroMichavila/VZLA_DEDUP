from __future__ import annotations

from pathlib import Path

from scrapers.pipelines.run_pipeline import run_pipeline


def run_sources_pipeline(
    config_path: Path,
    output_dir: Path,
    limit: int | None = None,
    keep_raw: bool = False,
) -> dict:
    """Compatibility wrapper for older imports under scrapers.sources.pipeline."""
    return run_pipeline(config_path=config_path, output_dir=output_dir, limit=limit, keep_raw=keep_raw)

