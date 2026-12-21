"""Verify exact angular bounds for standard Japanese basic grid squares."""

import pytest
from scripts.research.estat_mesh_rules import decode_mesh_bounds


@pytest.mark.parametrize(
    ("code", "expected"),
    [
        ("53392343", (127920, 501885, 127950, 501930)),
        ("53390000", (127200, 500400, 127230, 500445)),
        ("53397799", (129570, 503955, 129600, 504000)),
        ("00000000", (0, 360000, 30, 360045)),
        ("99797799", (239970, 647955, 240000, 648000)),
    ],
)
def test_exact_bounds(code: str, expected: tuple[int, int, int, int]) -> None:
    bounds = decode_mesh_bounds(code)

    assert bounds == expected
    assert all(type(value) is int for value in bounds)


@pytest.mark.parametrize(
    ("code", "reason"),
    [
        ("", "Expected eight ASCII digits"),
        ("5339234", "Expected eight ASCII digits"),
        ("533923431", "Expected eight ASCII digits"),
        ("5339234A", "Expected eight ASCII digits"),
        (" 53392343", "Expected eight ASCII digits"),
        ("53392343 ", "Expected eight ASCII digits"),
        ("5339\uff12343", "Expected eight ASCII digits"),
        ("53398343", "outside the supported domain"),
        ("53392943", "outside the supported domain"),
        ("53800000", "outside the supported domain"),
    ],
)
def test_invalid_code(code: str, reason: str) -> None:
    with pytest.raises(ValueError, match=reason):
        decode_mesh_bounds(code)


@pytest.mark.parametrize(
    ("code", "north", "east"),
    [
        ("53392343", "53392353", "53392344"),
        ("53392399", "53393309", "53392490"),
        ("53397799", "54390709", "53407090"),
    ],
)
def test_adjacent_meshes(code: str, north: str, east: str) -> None:
    south_bound, west_bound, north_bound, east_bound = decode_mesh_bounds(code)

    assert decode_mesh_bounds(north) == (
        north_bound,
        west_bound,
        north_bound + 30,
        east_bound,
    )
    assert decode_mesh_bounds(east) == (
        south_bound,
        east_bound,
        north_bound,
        east_bound + 45,
    )
