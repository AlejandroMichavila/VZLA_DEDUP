from __future__ import annotations

from pathlib import Path

from scrapers.pipelines.run_pipeline import run_pipeline
from scrapers.sanitizers.pii_detector import detect_pii


def test_demo_outputs_have_no_detectable_pii(tmp_path):
    output_dir = tmp_path / "demo"

    run_pipeline(config_path=Path("scrapers/config/sources.demo.yaml"), output_dir=output_dir)

    for path in (output_dir / "sanitized").glob("*.jsonl"):
        assert detect_pii(path.read_text(encoding="utf-8")) == []
