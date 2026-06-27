from __future__ import annotations

from scrapers.dedup.fingerprint import build_fingerprint


def mark_exact_duplicates(rows: list[dict], event_id: str = "acopio") -> tuple[list[dict], int]:
    seen: dict[str, int] = {}
    duplicates = 0
    for idx, row in enumerate(rows):
        fp = build_fingerprint(
            event_id=event_id,
            claim_type="acopio.center",
            location_text=row.get("city") or row.get("state") or row.get("address_area"),
            description=f"{row.get('name')} {' '.join(row.get('needs') or [])}",
        )
        row["fingerprint"] = fp
        row["dedup"] = {"exact_duplicate": fp in seen, "matched_index": seen.get(fp)}
        if fp in seen:
            duplicates += 1
        else:
            seen[fp] = idx
    return rows, duplicates

