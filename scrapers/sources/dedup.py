from __future__ import annotations

from scrapers.cleaners.person_dedup import mark_probable_duplicates, score_person_match
from scrapers.dedup.deduplicator import deduplicate_by_fingerprint
from scrapers.dedup.fingerprint import build_fingerprint

__all__ = [
    "build_fingerprint",
    "deduplicate_by_fingerprint",
    "mark_probable_duplicates",
    "score_person_match",
]
