from __future__ import annotations

from difflib import SequenceMatcher
from typing import Any

from scrapers.cleaners.normalization import normalized_key


def _phonetic(value: str | None) -> str:
    key = normalized_key(value)
    if not key:
        return ""
    try:
        import jellyfish  # type: ignore

        return jellyfish.nysiis(key)
    except Exception:
        return "".join(word[:4] for word in key.split())


def _similarity(left: str | None, right: str | None) -> float:
    a = normalized_key(left)
    b = normalized_key(right)
    if not a or not b:
        return 0.0
    try:
        import jellyfish  # type: ignore

        return float(jellyfish.jaro_winkler_similarity(a, b))
    except Exception:
        return SequenceMatcher(None, a, b).ratio()


def _block_keys(row: dict[str, Any]) -> list[tuple[str, str, str]]:
    name = row.get("name") or ""
    first_letters = normalized_key(name)[:3]
    place = normalized_key(row.get("city") or row.get("state") or row.get("location_text"))
    return [
        (_phonetic(name), first_letters, place[:8]),
        ("name_prefix", first_letters, place[:8]),
    ]


def mark_probable_duplicates(
    rows: list[dict[str, Any]],
    threshold: float = 0.86,
) -> tuple[list[dict[str, Any]], int]:
    buckets: dict[tuple[str, str, str], list[int]] = {}
    duplicates = 0

    for idx, row in enumerate(rows):
        row.setdefault("dedup", {"probable_duplicate": False, "matches": []})
        candidate_indexes: set[int] = set()
        for key in _block_keys(row):
            candidate_indexes.update(buckets.get(key, []))

        for other_idx in sorted(candidate_indexes):
            other = rows[other_idx]
            score = score_person_match(row, other)
            if score >= threshold:
                row["dedup"]["probable_duplicate"] = True
                row["dedup"]["matches"].append(
                    {
                        "matched_index": other_idx,
                        "score": round(score, 4),
                        "reason": "fuzzy_person_match",
                    }
                )
                duplicates += 1

        for key in _block_keys(row):
            buckets.setdefault(key, []).append(idx)

    return rows, duplicates


def score_person_match(left: dict[str, Any], right: dict[str, Any]) -> float:
    left_doc = left.get("identity_document_hmac")
    right_doc = right.get("identity_document_hmac")
    if left_doc and right_doc and left_doc == right_doc:
        return 0.98

    name_score = _similarity(left.get("name"), right.get("name"))
    location_score = max(
        _similarity(left.get("city"), right.get("city")),
        _similarity(left.get("state"), right.get("state")),
        _similarity(left.get("location_text"), right.get("location_text")),
    )
    status_score = _similarity(left.get("status"), right.get("status"))
    age_score = 0.0
    if left.get("age") and right.get("age"):
        age_score = 1.0 if abs(int(left["age"]) - int(right["age"])) <= 2 else 0.0
    elif left.get("age_range") and left.get("age_range") == right.get("age_range"):
        age_score = 0.8

    return (name_score * 0.55) + (location_score * 0.2) + (status_score * 0.15) + (age_score * 0.1)
