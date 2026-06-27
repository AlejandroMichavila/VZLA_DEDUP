from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PersonNote:
    note_type: str
    text: str
    confidence: float = 0.4

