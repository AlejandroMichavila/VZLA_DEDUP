from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Photo:
    url: str | None = None
    caption: str | None = None
    perceptual_hash: str | None = None

