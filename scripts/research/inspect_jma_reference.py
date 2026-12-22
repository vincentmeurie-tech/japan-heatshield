"""Inspect the physical structure of JMA reference resources."""

import csv
import io
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, is_zipfile

ROOT = Path("data/raw/jma/reference")
REPORT_PATH = ROOT / "physical-inspection-report.json"

EXPECTED_RESOURCES = {
    "amdmaster.index4": (
        2311984,
        "f6d6c8e9e61464835baf0de9a8e2e01f7cdc7a20b552b37b378414cf3b6386b9",
    ),
    "ame_master.zip": (
        53609,
        "4423eeb174199ad0a4324312f0cf42b2ef240c23f61339bca7d396a3e77c5727",
    ),
    "discnt_sfc.csv": (
        1040464,
        "738b5616c1907d8702735cd9ec72dba177e749402c79456f4402d9668ca37ee1",
    ),
    "smaster.index.zip": (
        40507,
        "e17b77400317828b36b457bc3b205c193aed214536b4929a3e9cbed67ea513c3",
    ),
    "specifications/amdmasterindex4_format.pdf": (
        88788,
        "9b79adcac7c1802335d4385fa7f73c3f4a7b07e23559efaffd1a07124d407c81",
    ),
    "specifications/amedas_instrumentation_20210226.pdf": (
        203285,
        "03985b34f2f55f35e7de0de5df8abf92f7691c0945eebad40a8ab670bd0fd683",
    ),
    "specifications/smasterindex_format.pdf": (
        285146,
        "e90ac6df08343405e5d4f71fc486876adbe74e018eebafa8b162156968e96400",
    ),
    "specifications/surface_discon_format.pdf": (
        250309,
        "85588315a0e2b4bfdc5520ada1fee5dc0b2fb47f0627b49ffba25a1fd222712d",
    ),
}

ENCODINGS = (
    "utf-8-sig",
    "utf-8",
    "cp932",
    "shift_jis",
    "euc_jp",
)


def verify_resource(
    path: Path,
    expected_size: int,
    expected_hash: str,
) -> bytes:
    """Verify the identity of an acquired resource."""
    raw = path.read_bytes()
    fingerprint = sha256(raw).hexdigest()

    if len(raw) != expected_size:
        raise ValueError(f"Unexpected resource size: {path}")

    if fingerprint != expected_hash:
        raise ValueError(f"Unexpected resource fingerprint: {path}")

    return raw


def detect_compatible_encodings(
    raw: bytes,
) -> dict[str, str]:
    """Identify successful strict decodings."""
    decoded: dict[str, str] = {}

    for encoding in ENCODINGS:
        try:
            text = raw.decode(encoding, errors="strict")
        except UnicodeDecodeError:
            continue

        decoded[encoding] = text

    return decoded


def length_distribution(
    lengths: list[int],
) -> dict[int, int]:
    """Summarize physical record lengths."""
    return dict(sorted(Counter(lengths).items()))


def inspect_delimiter(
    text: str,
    delimiter: str,
) -> dict[str, object]:
    """Profile records using a candidate field delimiter."""
    stream = io.StringIO(text, newline="")

    try:
        rows = list(
            csv.reader(
                stream,
                delimiter=delimiter,
                strict=True,
            )
        )
    except csv.Error as error:
        return {
            "valid": False,
            "error": str(error),
        }

    nonempty_rows = [row for row in rows if row]

    return {
        "valid": True,
        "record_count": len(rows),
        "nonempty_record_count": len(nonempty_rows),
        "field_count_distribution": length_distribution([len(row) for row in nonempty_rows]),
        "first_records": nonempty_rows[:5],
        "last_records": nonempty_rows[-3:],
    }


def inspect_text(raw: bytes) -> dict[str, object]:
    """Profile a potential text resource without normalization."""
    decoded = detect_compatible_encodings(raw)
    byte_lines = raw.splitlines()

    result: dict[str, object] = {
        "size_bytes": len(raw),
        "sha256": sha256(raw).hexdigest(),
        "utf8_bom": raw.startswith(b"\xef\xbb\xbf"),
        "null_byte_count": raw.count(b"\x00"),
        "crlf_count": raw.count(b"\r\n"),
        "lf_count": raw.count(b"\n"),
        "physical_line_count": len(byte_lines),
        "byte_length_distribution": length_distribution([len(line) for line in byte_lines]),
        "compatible_encodings": list(decoded),
        "first_bytes_hex": raw[:128].hex(),
    }

    if not decoded:
        result["status"] = "NO_COMPATIBLE_ENCODING"
        return result

    # Select a candidate for inspection, not a confirmed encoding.
    preview_encoding = next(iter(decoded))
    text = decoded[preview_encoding]
    lines = text.splitlines()

    result.update(
        {
            "status": "DECODED_FOR_INSPECTION",
            "preview_encoding": preview_encoding,
            "distinct_decoded_representations": len(set(decoded.values())),
            "character_length_distribution": length_distribution([len(line) for line in lines]),
            "first_lines": lines[:5],
            "last_lines": lines[-3:],
            "comma_profile": inspect_delimiter(text, ","),
            "tab_profile": inspect_delimiter(text, "\t"),
        }
    )

    return result


def inspect_zip(path: Path) -> dict[str, object]:
    """Inspect archive members without extracting them."""
    if not is_zipfile(path):
        raise ValueError(f"Invalid ZIP archive: {path}")

    members: list[dict[str, object]] = []

    with ZipFile(path) as archive:
        corrupt_member = archive.testzip()

        if corrupt_member is not None:
            raise ValueError(f"Corrupt ZIP member: {corrupt_member}")

        for member in archive.infolist():
            if member.is_dir():
                continue

            raw = archive.read(member)

            profile: dict[str, object] = {
                "filename": member.filename,
                "compressed_size": member.compress_size,
                "uncompressed_size": member.file_size,
                "sha256": sha256(raw).hexdigest(),
            }

            if raw.startswith(b"PK\x03\x04"):
                profile["content_type"] = "NESTED_ZIP"

            elif raw.startswith(b"%PDF-"):
                profile["content_type"] = "PDF"

            elif b"\x00" in raw:
                profile["content_type"] = "POTENTIAL_BINARY"
                profile["first_bytes_hex"] = raw[:128].hex()

            else:
                profile["content_type"] = "POTENTIAL_TEXT"
                profile["text_profile"] = inspect_text(raw)

            members.append(profile)

    return {
        "archive_valid": True,
        "file_count": len(members),
        "members": members,
    }


def inspect_resource(
    path: Path,
    raw: bytes,
) -> dict[str, object]:
    """Dispatch physical inspection by resource format."""
    if path.suffix.lower() == ".zip":
        return inspect_zip(path)

    if path.suffix.lower() == ".pdf":
        if not raw.startswith(b"%PDF-"):
            raise ValueError(f"Invalid PDF signature: {path}")

        return {
            "pdf_signature_valid": True,
            "header": raw[:16].decode(
                "ascii",
                errors="replace",
            ),
        }

    return inspect_text(raw)


def main() -> None:
    """Verify and inspect all acquired JMA reference resources."""
    resources: list[dict[str, object]] = []

    for filename, reference in EXPECTED_RESOURCES.items():
        expected_size, expected_hash = reference
        path = ROOT / filename

        raw = verify_resource(
            path,
            expected_size,
            expected_hash,
        )

        print(f"Verified: {filename} ({len(raw)} bytes)")

        profile = inspect_resource(path, raw)

        resources.append(
            {
                "filename": filename,
                "size_bytes": len(raw),
                "sha256": sha256(raw).hexdigest(),
                "profile": profile,
            }
        )

    report = {
        "resource_count": len(resources),
        "total_size_bytes": sum(reference[0] for reference in EXPECTED_RESOURCES.values()),
        "resources": resources,
    }

    REPORT_PATH.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print("\n=== PHYSICAL INSPECTION SUMMARY ===")
    print(f"Verified resources: {len(resources)}")
    print(f"Report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
