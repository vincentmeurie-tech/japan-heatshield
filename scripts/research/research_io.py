"""Shared deterministic serialization and exclusive resource creation."""

import json
from pathlib import Path


def json_bytes(value: object) -> bytes:
    """Serialize a structured report deterministically."""
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n"
    ).encode("utf-8")


def write_new(path: Path, content: bytes) -> None:
    """Create a resource without overwriting existing bytes."""
    with path.open("xb") as stream:
        stream.write(content)
