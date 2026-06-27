from __future__ import annotations

from scrapers.cleaners.person_dedup import mark_probable_duplicates, score_person_match


def test_fuzzy_person_dedup_marks_probable_duplicate_without_merging():
    rows = [
        {
            "name": "Maria Fernanda Perez",
            "state": "Miranda",
            "city": "Guarenas",
            "status": "missing",
            "age": 31,
        },
        {
            "name": "María F. Pérez",
            "state": "Miranda",
            "city": "Guarenas",
            "status": "missing",
            "age": 32,
        },
    ]

    scored = score_person_match(rows[0], rows[1])
    marked, duplicates = mark_probable_duplicates(rows, threshold=0.70)

    assert scored >= 0.70
    assert duplicates == 1
    assert marked[1]["dedup"]["probable_duplicate"] is True
    assert marked[0]["name"] == "Maria Fernanda Perez"
    assert marked[1]["name"] == "María F. Pérez"

