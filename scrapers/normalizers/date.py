from __future__ import annotations

import calendar
import re
from datetime import date, datetime


# Meses en español, en minúscula. Incluye variantes comunes en Venezuela
# (con/sin tilde no aplica aquí porque ninguno lleva tilde, pero sí
# "setiembre" como alternativa de "septiembre").
_MONTHS = {
    "enero": 1,
    "febrero": 2,
    "marzo": 3,
    "abril": 4,
    "mayo": 5,
    "junio": 6,
    "julio": 7,
    "agosto": 8,
    "septiembre": 9,
    "setiembre": 9,
    "octubre": 10,
    "noviembre": 11,
    "diciembre": 12,
}

# Alternancia de meses ordenada por longitud descendente para que el más
# largo gane (p. ej. "septiembre" antes que "setiembre").
_MONTH_ALT = "|".join(sorted(_MONTHS, key=len, reverse=True))

# yyyy-mm-dd con hora opcional (separador 'T' o espacio).
_ISO_RE = re.compile(
    r"^(?P<y>\d{4})-(?P<m>\d{1,2})-(?P<d>\d{1,2})"
    r"(?:[ T](?P<hh>\d{1,2}):(?P<mi>\d{2})(?::(?P<se>\d{2}))?)?$"
)

# dd/mm/yyyy o dd-mm-yyyy (también '.') con hora opcional. Día primero.
_DMY_RE = re.compile(
    r"^(?P<d>\d{1,2})[/.\-](?P<m>\d{1,2})[/.\-](?P<y>\d{4})"
    r"(?:[ T](?P<hh>\d{1,2}):(?P<mi>\d{2})(?::(?P<se>\d{2}))?)?$"
)

# Fecha completa con mes en palabra: "15 de mayo de 2024", "15 mayo 2024".
_DMY_WORD_RE = re.compile(
    r"^(?P<d>\d{1,2})\s+(?:de\s+)?(?P<mon>" + _MONTH_ALT + r")\s+(?:de\s+)?(?P<y>\d{4})$"
)

# Parciales mes/año.
_MY_NUM_RE = re.compile(r"^(?P<m>\d{1,2})[/.\-](?P<y>\d{4})$")  # 05/2024
_YM_NUM_RE = re.compile(r"^(?P<y>\d{4})[/.\-](?P<m>\d{1,2})$")  # 2024-05
_MY_WORD_RE = re.compile(  # "mayo 2024", "Mayo de 2024"
    r"^(?:de\s+)?(?P<mon>" + _MONTH_ALT + r")\s+(?:de\s+)?(?P<y>\d{4})$"
)


def normalize_date(raw: str | None) -> str | dict | None:
    """Normaliza una fecha en texto a ISO 8601.

    - Fecha completa  -> "YYYY-MM-DD" (o "YYYY-MM-DDTHH:MM:SS" si trae hora).
    - Fecha parcial   -> {"start": "YYYY-MM-01", "end": "YYYY-MM-<último día>"}.
    - No reconocida   -> None (nunca lanza excepción; el registro no se descarta).

    Las fechas numéricas se interpretan **día primero** (convención
    venezolana): "03/04/2024" es el 3 de abril, no el 4 de marzo.

    Es 100% offline: no depende de ninguna API ni servicio externo.

    Ejemplos:
        >>> normalize_date("15/05/2024")
        '2024-05-15'
        >>> normalize_date("mayo 2024")
        {'start': '2024-05-01', 'end': '2024-05-31'}
        >>> normalize_date("texto") is None
        True
    """
    if not isinstance(raw, str):
        return None
    text = " ".join(raw.split())
    if not text:
        return None
    low = text.lower()

    # 1) Completas.
    match = _ISO_RE.match(text) or _DMY_RE.match(text)
    if match:
        return _build_full(match)

    match = _DMY_WORD_RE.match(low)
    if match:
        return _full_date(int(match["y"]), _MONTHS[match["mon"]], int(match["d"]))

    # 2) Parciales (mes/año).
    match = _MY_NUM_RE.match(text) or _YM_NUM_RE.match(text)
    if match:
        return _month_range(int(match["y"]), int(match["m"]))

    match = _MY_WORD_RE.match(low)
    if match:
        return _month_range(int(match["y"]), _MONTHS[match["mon"]])

    return None


def _build_full(match: re.Match) -> str | None:
    y, mo, d = int(match["y"]), int(match["m"]), int(match["d"])
    iso = _full_date(y, mo, d)
    if iso is None:
        return None
    if match.groupdict().get("hh") is None:
        return iso
    try:
        moment = datetime(
            y, mo, d,
            int(match["hh"]),
            int(match["mi"]),
            int(match["se"]) if match.groupdict().get("se") else 0,
        )
    except ValueError:
        return None
    return moment.isoformat()


def _full_date(y: int, mo: int, d: int) -> str | None:
    try:
        return date(y, mo, d).isoformat()
    except ValueError:
        return None


def _month_range(y: int, mo: int) -> dict | None:
    if not 1 <= mo <= 12:
        return None
    try:
        last_day = calendar.monthrange(y, mo)[1]
        return {
            "start": date(y, mo, 1).isoformat(),
            "end": date(y, mo, last_day).isoformat(),
        }
    except ValueError:
        return None
