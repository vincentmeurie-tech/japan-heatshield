"""Independent, sample-specific GRIB2 diagnostic; standard library only."""

import hashlib
import json
import struct
import sys
import zipfile
from collections import Counter
from datetime import datetime, timedelta
from fractions import Fraction
from pathlib import Path

SAMPLE = Path("data/raw/jma/forecast/pilot/mesmodel_171205.zip")
ARCHIVE_SHA = "8dc4c542df80174d0a53be3926696189918046a1992a4fef1b5ed35df2fbe5ba"
META_SHA = "4e7d4d2de8f93f12f3e055b9977e7d314fac1f31ecd2d3d3927c76dd1d9ed32e"
MEMBER = "mesmodel_171205/Z__C_RJTD_20171205000000_MSM_GPV_Rjp_Lsurf_FH00-15_grib2.bin"
MEMBER_SHA = "91f1532457890357c4d93c599040b99460868c5176e448d247b5ff98684a12fb"
POINTS = 242905
ORIGIN = datetime(2017, 12, 5)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def uint(raw):
    return int.from_bytes(raw, "big")


def sint(raw):
    value = uint(raw)
    sign = 1 << (8 * len(raw) - 1)
    return -(value & (sign - 1)) if value & sign else value


def power(base, exponent):
    return Fraction(base) ** exponent


def integers(payload, width, n):
    require(0 <= width <= 32, "Unsupported simple packing width")
    require(len(payload) == (width * n + 7) // 8, "Unexpected packed size")
    if width == 0:
        yield from (0 for _ in range(n))
        return
    acc = bits = cursor = 0
    mask = (1 << width) - 1
    for _ in range(n):
        while bits < width:
            acc = (acc << 8) | payload[cursor]
            cursor += 1
            bits += 8
        bits -= width
        yield (acc >> bits) & mask
        acc &= (1 << bits) - 1


def packing(s5, s6, s7):
    require(len(s5) == 21 and uint(s5[9:11]) == 0, "Not template 5.0")
    require(s6 == b"\x00\x00\x00\x06\x06\xff", "Bitmap not supported")
    n = uint(s5[5:9])
    require(n == POINTS, "Unexpected value count")
    r = Fraction(struct.unpack(">f", s5[11:15])[0])
    e, d, width = sint(s5[15:17]), sint(s5[17:19]), s5[19]
    q = power(2, e) * power(10, -d)
    base = r * power(10, -d)
    threshold = (100 - base) / q
    floor_threshold = threshold.numerator // threshold.denominator
    minimum, maximum, above = None, None, 0
    for x in integers(s7[5:], width, n):
        minimum = x if minimum is None else min(minimum, x)
        maximum = x if maximum is None else max(maximum, x)
        above += x > floor_threshold
    low, high = base + minimum * q, base + maximum * q
    excess = max(Fraction(0), high - 100)
    return dict(
        reference=float(r),
        binary_scale=e,
        decimal_scale=d,
        bits=width,
        quantization_step=float(q),
        minimum=float(low),
        maximum=float(high),
        above_100=above,
        maximum_excess=float(excess),
        excess_in_steps=float(excess / q),
        excess_within_half_step=excess <= q / 2,
        excess_within_one_step=excess <= q,
    )


def fields(raw):
    require(raw[:4] == b"GRIB" and raw[6:8] == b"\x00\x02", "Unexpected indicator")
    require(uint(raw[8:16]) == len(raw) and raw[-4:] == b"7777", "Bad envelope")
    offset = 16
    expected = 1
    while offset < len(raw) - 4:
        size = uint(raw[offset : offset + 4])
        section = raw[offset + 4]
        require(size >= 5 and offset + size <= len(raw) - 4, "Bad section length")
        require(section == expected, f"Unexpected section {section}; expected {expected}")
        s = raw[offset : offset + size]
        offset += size
        if section == 1:
            ref = datetime(uint(s[12:14]), *s[14:19])
            require(ref == ORIGIN, "Unexpected reference time")
            expected = 3
        elif section == 3:
            require(uint(s[6:10]) == POINTS, "Unexpected grid size")
            expected = 4
        elif section == 4:
            s4 = s
            expected = 5
        elif section == 5:
            s5 = s
            expected = 6
        elif section == 6:
            s6 = s
            expected = 7
        else:
            yield s4, s5, s6, s
            expected = 4
    require(offset == len(raw) - 4 and expected == 4, "Incomplete field")


def inspect(raw):
    humidity, temperature, intervals = [], [], []
    counts = Counter()
    for s4, s5, s6, s7 in fields(raw):
        category, parameter = s4[9:11]
        template = uint(s4[7:9])
        counts[f"{category}:{parameter}:{template}"] += 1
        require(s4[17] == 1, "Expected hours")
        start = sint(s4[18:22])
        if (category, parameter) in {(0, 0), (1, 1)}:
            require(template == 0, "Unexpected temperature/humidity template")
            surface, scale, scaled = s4[22], sint(s4[23:24]), sint(s4[24:28])
            height = scaled * power(10, -scale)
            require(surface == 103 and height == Fraction(3, 2), "Unexpected height")
            item = dict(
                lead_hour=start,
                fixed_surface_code=surface,
                scale_factor=scale,
                scaled_value=scaled,
                height_m=float(height),
            )
            if category == 1:
                item.update(packing(s5, s6, s7))
                humidity.append(item)
            else:
                temperature.append(item)
        if template == 8:
            require(len(s4) >= 58 and s4[41] == 1, "Unexpected time range count")
            end = datetime(uint(s4[34:36]), *s4[36:41])
            require(s4[48] == 1, "Expected interval hours")
            duration = uint(s4[49:53])
            require(end == ORIGIN + timedelta(hours=start + duration), "Interval mismatch")
            intervals.append(
                dict(
                    category=category,
                    parameter=parameter,
                    statistical_process=s4[46],
                    start_hour=start,
                    end_hour=start + duration,
                    duration_hours=duration,
                )
            )
    require(sum(counts.values()) == 190, "Expected 190 fields")
    for group in (temperature, humidity):
        require(
            sorted(x["lead_hour"] for x in group) == list(range(16)), "Unexpected hourly support"
        )
    require(len(intervals) == 30, "Expected 30 interval fields")
    require(
        abs(max(x["maximum"] for x in humidity) - 100.01561546325684) < 1e-8,
        "Humidity maximum differs from previous ecCodes probe",
    )
    require(
        abs(min(x["minimum"] for x in humidity) - 13.783703804016113) < 1e-8,
        "Humidity minimum differs from previous ecCodes probe",
    )
    return dict(
        scope="PUBLIC_MSM_SAMPLE_ONLY",
        surface_fields=sum(counts.values()),
        temperature=temperature,
        humidity=humidity,
        humidity_cells=len(humidity) * POINTS,
        humidity_above_100=sum(x["above_100"] for x in humidity),
        intervals=intervals,
        descriptor_counts=dict(sorted(counts.items())),
        humidity_extrema_matches_eccodes=True,
    )


def selftest():
    require(sint(b"\x80\x03") == -3 and sint(b"\x00\x03") == 3, "Signed scale")
    require(list(integers(bytes([0b00101110, 0b01000000]), 3, 3)) == [1, 3, 4], "Unaligned packing")
    require(list(integers(b"", 0, 3)) == [0, 0, 0], "Constant field")
    require(15 * power(10, -1) == Fraction(3, 2), "Height")


def main():
    selftest()
    if "--selftest" in sys.argv:
        print("Synthetic packing checks: PASS")
        return
    meta = Path(str(SAMPLE) + ".metadata.json")
    before = digest(SAMPLE), digest(meta)
    require(before == (ARCHIVE_SHA, META_SHA), "Raw fingerprint mismatch")
    with zipfile.ZipFile(SAMPLE) as archive:
        raw = archive.read(MEMBER)
    require(hashlib.sha256(raw).hexdigest() == MEMBER_SHA, "Member fingerprint mismatch")
    report = inspect(raw)
    require((digest(SAMPLE), digest(meta)) == before, "Raw fingerprints changed")
    report["raw_unchanged"] = True
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
