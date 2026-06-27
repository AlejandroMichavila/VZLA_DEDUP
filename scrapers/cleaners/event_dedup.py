from __future__ import annotations

from scrapers.dedup.fingerprint import build_fingerprint


def mark_exact_duplicates(rows: list[dict], event_id: str = "event") -> tuple[list[dict], int]:
    seen: dict[str, int] = {}
    duplicates = 0
    for idx, row in enumerate(rows):
        fp = row.get("fingerprint") or build_fingerprint(
            event_id=event_id,
            claim_type=row.get("event_type") or "event",
            location_text=row.get("location_text"),
            description=row.get("description") or row.get("title") or "",
        )
        row["fingerprint"] = fp
        row["dedup"] = {"exact_duplicate": fp in seen, "matched_index": seen.get(fp)}
        if fp in seen:
            duplicates += 1
        else:
            seen[fp] = idx
    return rows, duplicates

