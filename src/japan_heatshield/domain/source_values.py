"""Validated scalar representations shared with the historical FDMA audit."""

from datetime import date, datetime, time
from typing import TypeGuard
from unicodedata import normalize


def is_valid_count(value: object) -> TypeGuard[int]:
    """Accept only non-negative integers, excluding booleans."""
    return type(value) is int and value >= 0


def normalize_prefecture_code(value: object) -> int:
    """Normalize documented identifier representations without coercing floats."""
    if type(value) is int:
        code = value
    elif isinstance(value, str):
        text = normalize("NFKC", value).strip()
        if not text.isascii() or not text.isdecimal():
            raise ValueError(f"Invalid prefecture code: {value!r}")
        code = int(text)
    else:
        raise ValueError(f"Invalid prefecture code: {value!r}")

    if not 1 <= code <= 47:
        raise ValueError(f"Prefecture code outside reference domain: {code}")

    return code


def normalize_observation_date(value: object) -> date:
    """Accept dates and naive midnight datetimes from the source."""
    if isinstance(value, datetime):
        if value.tzinfo is not None or value.time() != time.min:
            raise ValueError(f"Invalid observation datetime: {value!r}")
        return value.date()
    if type(value) is date:
        return value
    raise ValueError(f"Invalid observation date: {value!r}")
