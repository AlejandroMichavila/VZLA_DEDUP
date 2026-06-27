from __future__ import annotations

from scrapers.cleaners.person_dedup import mark_probable_duplicates


def test_fuzzy_dedup_uses_configurable_threshold_and_preserves_records():
    rows = [
        {"name": "Ana Valentina Rios", "status": "missing", "state": "Miranda", "city": "Guarenas", "age": 29},
        {"name": "Ana V. Rios", "status": "missing", "state": "Miranda", "city": "Guarenas", "age": 30},
    ]

    marked, duplicates = mark_probable_duplicates(rows, threshold=0.70)

    assert duplicates == 1
    assert marked[1]["dedup"]["probable_duplicate"] is True
    assert marked[0]["name"] == "Ana Valentina Rios"
    assert marked[1]["name"] == "Ana V. Rios"

