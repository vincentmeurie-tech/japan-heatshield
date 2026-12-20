"""Test JMA pilot station reference normalization."""

from datetime import date

import pytest
from scripts.research.normalize_jma_pilot_reference import (
    decode_coordinate,
    normalize_period,
)


@pytest.mark.parametrize(
    ("value", "is_latitude", "expected"),
    [
        ("354140", True, 35.69),
        ("1394560", False, 139.76),
        ("354150", True, 35.6916666667),
        ("1394500", False, 139.75),
        ("344090", True, 34.6816666667),
        ("1353110", False, 135.5183333333),
        ("000000", True, 0.0),
        ("0000000", False, 0.0),
        ("900000", True, 90.0),
        ("1800000", False, 180.0),
    ],
)
def test_coordinate_conversion(
    value: str,
    is_latitude: bool,
    expected: float,
) -> None:
    assert decode_coordinate(
        value,
        is_latitude=is_latitude,
    ) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("value", "is_latitude"),
    [
        ("35414", True),
        ("3541400", True),
        ("139456", False),
        ("356000", True),
        ("1396000", False),
        ("910000", True),
        ("1810000", False),
        ("900001", True),
        ("1800001", False),
        ("35a140", True),
        ("３５４１４０", True),
        ("-35140", True),
        ("", True),
    ],
)
def test_invalid_coordinate(
    value: str,
    is_latitude: bool,
) -> None:
    with pytest.raises(ValueError):
        decode_coordinate(
            value,
            is_latitude=is_latitude,
        )


def test_closed_source_period() -> None:
    assert normalize_period(
        date(2008, 6, 25),
        date(2014, 12, 1),
    ) == (
        date(2008, 6, 25),
        date(2014, 12, 2),
    )


def test_open_source_period() -> None:
    assert normalize_period(
        date(2014, 12, 2),
        None,
    ) == (
        date(2014, 12, 2),
        None,
    )


def test_single_day_period() -> None:
    assert normalize_period(
        date(2024, 7, 1),
        date(2024, 7, 1),
    ) == (
        date(2024, 7, 1),
        date(2024, 7, 2),
    )


def test_leap_year_period() -> None:
    assert normalize_period(
        date(2024, 2, 1),
        date(2024, 2, 29),
    ) == (
        date(2024, 2, 1),
        date(2024, 3, 1),
    )


def test_reversed_period() -> None:
    with pytest.raises(ValueError):
        normalize_period(
            date(2024, 7, 2),
            date(2024, 7, 1),
        )
