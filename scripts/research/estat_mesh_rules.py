"""Pure geographical interpretation rules for e-Stat grid squares."""


def decode_mesh_bounds(code: str) -> tuple[int, int, int, int]:
    """Decode a tertiary grid code into south, west, north and east arcseconds.

    Each primary grid contains 8 secondary cells per axis, each divided into
    10 tertiary cells per axis. The angular steps are 30 arcseconds in latitude
    and 45 in longitude. The coordinate origins are 0 and 100 degrees respectively.
    Structural validity does not establish territorial membership or data coverage.
    """
    if len(code) != 8 or not code.isascii() or not code.isdecimal():
        raise ValueError(f"Expected eight ASCII digits: {code!r}")

    a, b = int(code[:2]), int(code[2:4])
    c, d, e, f = map(int, code[4:])

    if b > 79 or c > 7 or d > 7:
        raise ValueError(f"Grid square code outside the supported domain: {code!r}")

    south = 30 * (80 * a + 10 * c + e)
    west = 360_000 + 45 * (80 * b + 10 * d + f)

    return south, west, south + 30, west + 45
