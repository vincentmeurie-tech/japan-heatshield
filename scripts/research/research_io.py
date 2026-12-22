"""Shared deterministic serialization and exclusive resource creation."""

import json
from math import isfinite
from pathlib import Path
from typing import Never


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key!r}")
        result[key] = value
    return result


def _reject_constant(token: str) -> Never:
    raise ValueError(f"Non-finite JSON constant: {token}")


def _finite_float(token: str) -> float:
    value = float(token)
    if not isfinite(value):
        raise ValueError(f"Non-finite JSON number: {token}")
    return value


def strict_json_loads(raw: bytes | str) -> object:
    """Reject ambiguous objects and non-finite numbers at any nesting level."""
    value: object = json.loads(
        raw,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
        parse_float=_finite_float,
    )
    return value


def json_bytes(value: object) -> bytes:
    """Serialize a structured report deterministically."""
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def write_new(path: Path, content: bytes) -> None:
    """Create a resource without overwriting existing bytes."""
    with path.open("xb") as stream:
        stream.write(content)
