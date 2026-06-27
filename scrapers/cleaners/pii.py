from __future__ import annotations

from scrapers.sanitizers.pii_redactor import redact_pii
from scrapers.sanitizers.pii_tokenizer import hmac_token


def redact_value(value: str | None) -> str | None:
    if value is None:
        return None
    redacted = redact_pii(str(value))
    return redacted or None


def token_or_redaction(value: str | None, secret_env: str, label: str) -> str | None:
    if not value:
        return None
    try:
        return hmac_token(str(value), secret_env=secret_env)
    except RuntimeError:
        return f"[REDACTED_{label}]"

