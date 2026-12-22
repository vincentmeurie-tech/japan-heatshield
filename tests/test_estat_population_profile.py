"""Exercise the T001100 pilot archive profile without institutional files."""

import csv
from hashlib import sha256
from io import BytesIO, StringIO
from zipfile import ZIP_STORED, ZipFile, ZipInfo

import pytest
from scripts.research.profile_estat_population import (
    DisseminationScope,
    PopulationProfile,
    profile_population_archive,
)

HEADER = ("KEY_CODE", "HTKSYORI", "HTKSAKI", "GASSAN") + tuple(
    f"T001100{index:03d}" for index in range(1, 51)
)
LABELS = ("", "", "", "") + tuple(
    "0\uff5e14" if index == 4 else f"Field {index}" for index in range(1, 51)
)
MEMBER = "tblT001100S5339.txt"


def observation(
    code: str,
    total: int = 0,
    *,
    status: str = "0",
    destination: str = "",
    sources: str = "",
    ages: tuple[str, str, str, str] = ("0", "0", "0", "0"),
) -> tuple[str, ...]:
    age_fields = ("T001100004", "T001100010", "T001100019", "T001100022")
    values = dict.fromkeys(HEADER, "0")
    values.update(
        {
            "KEY_CODE": code,
            "HTKSYORI": status,
            "HTKSAKI": destination,
            "GASSAN": sources,
            "T001100001": str(total),
            "T001100002": str(total // 2),
            "T001100003": str(total - total // 2),
            **dict(zip(age_fields, ages, strict=True)),
        }
    )
    return tuple(values[column] for column in HEADER)


def table_bytes(
    rows: tuple[tuple[str, ...], ...],
    *,
    header: tuple[str, ...] = HEADER,
    labels: tuple[str, ...] = LABELS,
) -> bytes:
    stream = StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\r\n")
    writer.writerows((header, labels, *rows))
    return stream.getvalue().encode("cp932")


def archive_bytes(payload: bytes, *members: str) -> bytes:
    stream = BytesIO()
    with ZipFile(stream, "w", compression=ZIP_STORED) as archive:
        for member in members or (MEMBER,):
            archive.writestr(ZipInfo(member), payload)
    return stream.getvalue()


def profile(
    raw: bytes,
    *,
    scope: DisseminationScope = "primary_mesh",
    scope_code: str = "5339",
) -> PopulationProfile:
    return profile_population_archive(
        raw, expected_sha256=sha256(raw).hexdigest(), scope=scope, scope_code=scope_code
    )


@pytest.fixture
def population_rows() -> tuple[tuple[str, ...], ...]:
    return (
        observation("53392343", 10, ages=("1", "3", "4", "2")),
        observation(
            "53392344",
            2,
            status="2",
            destination="53392353",
            ages=("*", "*", "*", "*"),
        ),
        observation(
            "53392353",
            5,
            status="1",
            sources="53392344",
            ages=("1", "2", "4", "1"),
        ),
        observation("53392354"),
    )


def test_population_profile(population_rows: tuple[tuple[str, ...], ...]) -> None:
    payload = table_bytes(population_rows)
    raw = archive_bytes(payload)
    result = profile(raw)

    assert result == {
        "table_id": "T001100",
        "reference_year": 2020,
        "scope": "primary_mesh",
        "scope_code": "5339",
        "archive_sha256": sha256(raw).hexdigest(),
        "member_name": MEMBER,
        "member_sha256": sha256(payload).hexdigest(),
        "column_count": 54,
        "label_difference_columns": ["T001100004"],
        "row_count": 4,
        "population_total": 17,
        "population_male": 8,
        "population_female": 9,
        "record_count_by_status": {"0": 2, "1": 1, "2": 1},
        "population_by_status": {"0": 10, "1": 5, "2": 2},
        "age_totals": {
            "population_0_14": 2,
            "population_15_64": 5,
            "population_65_plus": 8,
            "population_75_plus": 3,
        },
        "suppressed_age_row_count": 1,
        "group_population_total": 17,
        "zero_population_mesh_count": 1,
        "minimum_mesh_population": 0,
        "maximum_mesh_population": 10,
    }
    assert profile(raw) == result


def test_prefectural_scope_does_not_impose_primary_prefix() -> None:
    payload = table_bytes((observation("36533758", 1), observation("53390000", 2)))
    raw = archive_bytes(payload, "tblT001100S13.txt")
    result = profile(raw, scope="prefecture", scope_code="13")

    assert result["scope"] == "prefecture"
    assert result["scope_code"] == "13"
    assert result["row_count"] == 2
    assert result["population_total"] == 3


def test_archive_digest_mismatch() -> None:
    raw = archive_bytes(table_bytes((observation("53390000"),)))
    with pytest.raises(ValueError, match="Archive SHA-256 mismatch"):
        profile_population_archive(
            raw, expected_sha256="0" * 64, scope="primary_mesh", scope_code="5339"
        )


def test_invalid_zip() -> None:
    with pytest.raises(ValueError, match="Invalid population ZIP archive"):
        profile(b"not a zip")


def test_member_crc_failure() -> None:
    payload = table_bytes((observation("53390000"),))
    raw = archive_bytes(payload)
    corrupted = raw.replace(payload, b"X" + payload[1:], 1)
    assert corrupted != raw

    with pytest.raises(ValueError, match="Invalid population ZIP archive"):
        profile(corrupted)


@pytest.mark.parametrize(
    "members",
    [
        ("other.txt",),
        (MEMBER, "other.txt"),
        ("subdirectory/" + MEMBER,),
    ],
    ids=["unexpected-name", "multiple-members", "nested-member"],
)
def test_unexpected_archive_members(members: tuple[str, ...]) -> None:
    raw = archive_bytes(table_bytes((observation("53390000"),)), *members)
    with pytest.raises(ValueError, match="Unexpected population archive members"):
        profile(raw)


@pytest.mark.parametrize(
    ("scope", "scope_code"),
    [
        ("prefecture", "00"),
        ("prefecture", "48"),
        ("prefecture", "1"),
        ("primary_mesh", "5380"),
        ("primary_mesh", "539"),
    ],
)
def test_invalid_scope(scope: DisseminationScope, scope_code: str) -> None:
    raw = archive_bytes(table_bytes((observation("53390000"),)))
    with pytest.raises(ValueError, match="Invalid dissemination scope code"):
        profile(raw, scope=scope, scope_code=scope_code)


def test_primary_scope_rejects_foreign_mesh() -> None:
    raw = archive_bytes(table_bytes((observation("53400000"),)))
    with pytest.raises(ValueError, match="outside primary mesh 5339"):
        profile(raw)


def test_invalid_encoding() -> None:
    with pytest.raises(ValueError, match="Unsupported pilot text encoding"):
        profile(archive_bytes(b"\x81"))


def test_observation_decoders_must_agree() -> None:
    row = list(observation("53390000"))
    row[-1] = "\uff5e"
    raw = archive_bytes(table_bytes((tuple(row),)))

    with pytest.raises(ValueError, match="Observation records differ between decoders"):
        profile(raw)


@pytest.mark.parametrize(
    "header", [HEADER[:-1], (*HEADER[:-1], HEADER[-2]), (*HEADER[:-1], "UNKNOWN")]
)
def test_unexpected_header(header: tuple[str, ...]) -> None:
    raw = archive_bytes(table_bytes((observation("53390000"),), header=header))
    with pytest.raises(ValueError, match="Unexpected population header"):
        profile(raw)


@pytest.mark.parametrize("labels", [LABELS[:-1], ("not empty", *LABELS[1:]), (*LABELS[:-1], "")])
def test_unexpected_labels(labels: tuple[str, ...]) -> None:
    raw = archive_bytes(table_bytes((observation("53390000"),), labels=labels))
    with pytest.raises(ValueError, match="Invalid population label row"):
        profile(raw)


@pytest.mark.parametrize("row", [observation("53390000")[:-1], (*observation("53390000"), "0")])
def test_unexpected_row_width(row: tuple[str, ...]) -> None:
    raw = archive_bytes(table_bytes((row,)))
    with pytest.raises(ValueError, match="Invalid population row width at line 3"):
        profile(raw)


def test_empty_observation_support() -> None:
    with pytest.raises(ValueError, match="No population observations"):
        profile(archive_bytes(table_bytes(())))


def test_duplicate_mesh_code() -> None:
    row = observation("53390000")
    with pytest.raises(ValueError, match="Duplicate population mesh code"):
        profile(archive_bytes(table_bytes((row, row))))


def test_unresolved_confidentiality_group() -> None:
    row = observation("53390000", 1, status="2", destination="53390001", ages=("*", "*", "*", "*"))
    with pytest.raises(ValueError, match="Non-reciprocal aggregation link"):
        profile(archive_bytes(table_bytes((row,))))


def test_invalid_population_preserves_source_line() -> None:
    row = list(observation("53390000"))
    row[4] = "1"
    with pytest.raises(ValueError, match="line 3: Population by sex does not reconcile"):
        profile(archive_bytes(table_bytes((tuple(row),))))


def test_malformed_csv() -> None:
    with pytest.raises(ValueError, match="Invalid population CSV at line 1"):
        profile(archive_bytes(b'"unterminated'))


def test_multiline_record() -> None:
    with pytest.raises(ValueError, match="Multiline population record at line 1"):
        profile(archive_bytes(b'"first\nsecond",x\n'))
