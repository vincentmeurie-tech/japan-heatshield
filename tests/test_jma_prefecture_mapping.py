"""Test documented JMA pilot geographical correspondences."""

from collections import Counter

import pytest
from scripts.research.map_jma_pilot_prefectures import (
    canonical_prefecture_code,
    expected_station_days,
    resolve_prefecture_code,
)

REFERENCE_CODES = frozenset(range(1, 48))


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1, "01"),
        (9, "09"),
        (13, "13"),
        (27, "27"),
        (47, "47"),
        ("01", "01"),
        ("０１", "01"),
    ],
)
def test_canonical_prefecture_code(
    value: object,
    expected: str,
) -> None:
    assert canonical_prefecture_code(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        0,
        48,
        True,
        1.0,
        None,
        "",
    ],
)
def test_invalid_prefecture_code(value: object) -> None:
    with pytest.raises(ValueError):
        canonical_prefecture_code(value)


@pytest.mark.parametrize(
    ("station_id", "station_name", "region", "expected"),
    [
        ("412", "札幌", "石狩支庁", 1),
        ("412", "札幌", "石狩振興", 1),
        ("662", "東京", "東京都", 13),
        ("772", "大阪", "大阪府", 27),
        ("936", "那覇", "沖縄県", 47),
    ],
)
def test_documented_correspondences(
    station_id: str,
    station_name: str,
    region: str,
    expected: int,
) -> None:
    assert (
        resolve_prefecture_code(
            station_id,
            station_name,
            region,
            REFERENCE_CODES,
        )
        == expected
    )


def test_unknown_station() -> None:
    with pytest.raises(ValueError, match="Unauthorized pilot station"):
        resolve_prefecture_code(
            "999",
            "東京",
            "東京都",
            REFERENCE_CODES,
        )


def test_inconsistent_station_identity() -> None:
    with pytest.raises(ValueError, match="Unexpected historical"):
        resolve_prefecture_code(
            "412",
            "東京",
            "東京都",
            REFERENCE_CODES,
        )


def test_inconsistent_historical_region() -> None:
    with pytest.raises(ValueError, match="Unexpected historical"):
        resolve_prefecture_code(
            "412",
            "札幌",
            "東京都",
            REFERENCE_CODES,
        )


def test_undocumented_regional_representation() -> None:
    with pytest.raises(ValueError, match="Unexpected historical"):
        resolve_prefecture_code(
            "412",
            "札幌",
            "北海道",
            REFERENCE_CODES,
        )


def test_missing_prefecture_in_reference() -> None:
    reference = REFERENCE_CODES - {1}

    with pytest.raises(ValueError, match="outside verified reference"):
        resolve_prefecture_code(
            "412",
            "札幌",
            "石狩振興",
            reference,
        )


def test_expected_station_day_domain() -> None:
    keys = expected_station_days()

    assert len(keys) == 309

    counts = Counter(station_id for station_id, _ in keys)

    assert counts == {
        "412": 62,
        "662": 123,
        "772": 62,
        "936": 62,
    }
