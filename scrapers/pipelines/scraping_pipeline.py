from __future__ import annotations

from pathlib import Path
from typing import Iterable

from scrapers.adapters.registry import get_adapter
from scrapers.cleaners.acopio_dedup import mark_exact_duplicates as mark_acopio_duplicates
from scrapers.cleaners.event_dedup import mark_exact_duplicates as mark_event_duplicates
from scrapers.cleaners.person_dedup import mark_probable_duplicates
from scrapers.cleaners.validation import assert_entity_sanitized
from scrapers.dedup.deduplicator import deduplicate_by_fingerprint
from scrapers.dedup.fingerprint import build_fingerprint
from scrapers.exporters.jsonl_exporter import export_stream, export_summary
from scrapers.extractors.claim_extractor import extract_claim_candidates
from scrapers.models.document import Document
from scrapers.parsers.registry import get_parser
from scrapers.sanitizers.pii_redactor import redact_pii
from scrapers.sources.loader import load_sources
from scrapers.validators.quality import assert_sanitized, confidence_from_tier


def _passes_keywords(text: str, keywords: Iterable[str]) -> bool:
    kw = [k.lower() for k in keywords or [] if k]
    if not kw:
        return True
    lower = (text or "").lower()
    return any(k in lower for k in kw)


def run_scraping_pipeline(
    config_path: Path,
    output_dir: Path,
    limit: int | None = None,
    keep_raw: bool = False,
) -> dict:
    config_path = Path(config_path)
    output_dir = Path(output_dir)
    project, sources = load_sources(config_path)
    event_id = project.get("event_id", "unknown_event")
    person_dedup_config = (project.get("dedup") or {}).get("person", {})
    person_duplicate_threshold = float(person_dedup_config.get("probable_duplicate_threshold", 0.86))

    sanitized_dir = output_dir / "sanitized"
    raw_dir = output_dir / "raw_quarantine"

    documents: list[dict] = []
    legacy_claims: list[dict] = []
    persons: list[dict] = []
    acopio: list[dict] = []
    events: list[dict] = []
    errors: list[dict] = []
    sources_processed = 0

    for source in sources:
        if not source.enabled:
            continue
        sources_processed += 1

        try:
            adapter = get_adapter(source.type)
            parser = get_parser(source.parser)
            records = list(adapter.fetch(source))
            if limit is not None:
                records = records[:limit]

            for record in records:
                text_for_filter = record.text or ""
                if record.json_data is not None and not text_for_filter:
                    text_for_filter = str(record.json_data)[:5000]
                if not _passes_keywords(text_for_filter, source.required_keywords):
                    continue

                sanitized_text = redact_pii(record.text or "")
                sanitized_title = redact_pii(record.title or "")
                if not assert_sanitized(sanitized_text):
                    errors.append({"source_id": source.id, "error": "PII detectada después de saneamiento"})
                    continue

                doc_row = {
                    "source_id": record.source_id,
                    "source_name": record.source_name,
                    "source_url": record.source_url,
                    "title": sanitized_title or None,
                    "text": sanitized_text[:2000],
                    "raw_hash": record.raw_hash,
                    "trust_tier": record.trust_tier,
                    "fetched_at": record.fetched_at,
                    "metadata": record.metadata,
                }
                documents.append(doc_row)

                if keep_raw:
                    raw_dir.mkdir(parents=True, exist_ok=True)
                    (raw_dir / f"{record.source_id}_{(record.raw_hash or 'record')[:12]}.txt").write_text(
                        sanitized_text,
                        encoding="utf-8",
                    )

                parsed = parser.parse(record, source, project)
                persons.extend(_sanitize_entities(parsed.get("persons", []), errors, source.id))
                acopio.extend(_sanitize_entities(parsed.get("acopio", []), errors, source.id))
                events.extend(_sanitize_entities(parsed.get("events", []), errors, source.id))

                legacy_claims.extend(_legacy_claims(record, sanitized_title, sanitized_text, event_id, project))

        except Exception as exc:
            errors.append({"source_id": source.id, "error": str(exc)})

    persons, person_duplicates = mark_probable_duplicates(persons, threshold=person_duplicate_threshold)
    acopio, acopio_duplicates = mark_acopio_duplicates(acopio, event_id=event_id)
    events, event_duplicates = mark_event_duplicates(events, event_id=event_id)
    deduped_claims, claim_duplicates = deduplicate_by_fingerprint(legacy_claims)

    outputs = {
        "persons": sanitized_dir / "persons.jsonl",
        "acopio": sanitized_dir / "acopio.jsonl",
        "events": sanitized_dir / "events.jsonl",
        "documents": sanitized_dir / "documents.jsonl",
        "claims": sanitized_dir / "claims.jsonl",
        "summary": output_dir / "run_summary.json",
    }

    counts = {
        "persons_exported": export_stream(outputs["persons"], persons),
        "acopio_exported": export_stream(outputs["acopio"], acopio),
        "events_exported": export_stream(outputs["events"], events),
        "documents_exported": export_stream(outputs["documents"], documents),
        "claims_exported": export_stream(outputs["claims"], deduped_claims),
    }

    summary = {
        "config_path": str(config_path),
        "output_dir": str(output_dir),
        "sources_processed": sources_processed,
        "records_exported": len(persons) + len(acopio) + len(events),
        "persons_detected": len(persons),
        "acopio_detected": len(acopio),
        "events_detected": len(events),
        "claims_detected": len(legacy_claims),
        "claims_deduplicated": claim_duplicates,
        "person_probable_duplicates": person_duplicates,
        "dedup_config": {
            "person": {
                "probable_duplicate_threshold": person_duplicate_threshold,
                "strong_duplicate_threshold": float(person_dedup_config.get("strong_duplicate_threshold", 0.93)),
                "require_human_review": bool(person_dedup_config.get("require_human_review", True)),
            }
        },
        "acopio_exact_duplicates": acopio_duplicates,
        "event_exact_duplicates": event_duplicates,
        "errors": errors,
        "outputs": {name: str(path) for name, path in outputs.items()},
        **counts,
    }
    export_summary(outputs["summary"], summary)
    return summary


def _sanitize_entities(entities: list, errors: list[dict], source_id: str) -> list[dict]:
    rows: list[dict] = []
    for entity in entities:
        row = entity.to_sanitized_dict()
        if assert_entity_sanitized(row):
            rows.append(row)
        else:
            errors.append({"source_id": source_id, "error": "Entidad tipada contiene PII después de saneamiento"})
    return rows


def _legacy_claims(record, sanitized_title: str, sanitized_text: str, event_id: str, project: dict) -> list[dict]:
    document = Document(
        source_id=record.source_id,
        source_name=record.source_name,
        source_url=record.source_url,
        title=sanitized_title,
        text=sanitized_text,
        raw_hash=record.raw_hash or "",
        trust_tier=record.trust_tier,
        fetched_at=record.fetched_at,
        published_at=record.published_at,
        metadata=record.metadata,
    )
    claims = []
    candidates = extract_claim_candidates(
        document,
        event_id=event_id,
        default_country=project.get("default_country"),
    )
    for candidate in candidates:
        fingerprint = build_fingerprint(
            event_id=candidate["event_id"],
            claim_type=candidate["claim_type"],
            location_text=candidate.get("location_text"),
            description=candidate["description"],
        )
        claims.append(
            {
                "claim_id": f"claim_{fingerprint[:16]}",
                "fingerprint": fingerprint,
                "event_id": candidate["event_id"],
                "source_id": candidate["source_id"],
                "source_name": candidate["source_name"],
                "source_url": candidate["source_url"],
                "claim_type": candidate["claim_type"],
                "description": candidate["description"],
                "location_text": candidate.get("location_text"),
                "confidence_score": confidence_from_tier(record.trust_tier),
                "verification_status": "new",
                "evidence_text": candidate["evidence_text"],
                "fetched_at": candidate["fetched_at"],
                "metadata": {"trust_tier": record.trust_tier, "raw_hash": record.raw_hash},
            }
        )
    return claims
