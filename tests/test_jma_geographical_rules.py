"""Verify geographical correspondence rules for JMA surface references."""

import pytest
from scripts.research.jma_geographical_rules import (
    MappingStatus,
    classify_region,
)

PREFECTURES = {
    "北海道": 1,
    "東京都": 13,
    "大阪府": 27,
    "沖縄県": 47,
}


@pytest.mark.parametrize(
    ("region", "expected_code"),
    [
        ("北海道", 1),
        ("東京都", 13),
        ("大阪府", 27),
        ("沖縄県", 47),
        ("石狩支庁", 1),
        ("石狩振興", 1),
        ("網走支庁", 1),
        ("オホーツ", 1),
        ("宗谷支庁", 1),
        ("宗谷総合", 1),
        ("十勝総合", 1),
        ("根室振興", 1),
    ],
)
def test_established_correspondence(
    region: str,
    expected_code: int,
) -> None:
    assert classify_region(region, PREFECTURES) == (
        MappingStatus.MAPPED,
        expected_code,
    )


@pytest.mark.parametrize(
    "region",
    [
        "",
        "unknown",
        "東京",
        "石狩",
        "石狩振興局",
        "東京都 ",
    ],
)
def test_unresolved_region(region: str) -> None:
    assert classify_region(region, PREFECTURES) == (
        MappingStatus.UNRESOLVED,
        None,
    )


def test_outside_domain() -> None:
    assert classify_region("南極", PREFECTURES) == (
        MappingStatus.OUTSIDE_DOMAIN,
        None,
    )


def test_hokkaido_requires_reference_correspondence() -> None:
    assert classify_region("石狩支庁", {"東京都": 13}) == (
        MappingStatus.UNRESOLVED,
        None,
    )


def test_reference_is_not_modified() -> None:
    reference = PREFECTURES.copy()

    classify_region("石狩支庁", reference)

    assert reference == PREFECTURES
