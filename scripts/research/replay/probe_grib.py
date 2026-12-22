"""One-off offline inventory of the official 2017 MSM sample; not production code."""

import hashlib
import io
import json
import shutil
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path("data/raw/jma/forecast")
SAMPLE = ROOT / "pilot/mesmodel_171205.zip"
RAW_SHA = "8dc4c542df80174d0a53be3926696189918046a1992a4fef1b5ed35df2fbe5ba"
META_SHA = "4e7d4d2de8f93f12f3e055b9977e7d314fac1f31ecd2d3d3927c76dd1d9ed32e"
MEMBERS = {
    "mesmodel_171205/Z__C_RJTD_20171205000000_MSM_GPV_Rjp_L-pall_FH00-15_grib2.bin": 50522465,
    "mesmodel_171205/Z__C_RJTD_20171205000000_MSM_GPV_Rjp_Lsurf_FH00-15_grib2.bin": 69241393,
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def scan(stream, size):
    """Count envelopes and field sections independently of ecCodes."""
    messages = 0
    sections = Counter()
    fields_per_envelope = Counter()
    while stream.tell() < size:
        start = stream.tell()
        hdr = stream.read(16)
        if len(hdr) != 16 or hdr[:4] != b"GRIB" or hdr[7] != 2:
            raise ValueError(f"Invalid GRIB2 indicator at offset {start}")
        total = int.from_bytes(hdr[8:16], "big")
        end = start + total
        if total < 20 or end > size:
            raise ValueError(f"Invalid GRIB2 envelope length at offset {start}")
        counts = Counter()
        while stream.tell() < end - 4:
            prefix = stream.read(5)
            if len(prefix) != 5:
                raise ValueError("Incomplete GRIB2 section header")
            length = int.from_bytes(prefix[:4], "big")
            section = prefix[4]
            if section not in range(1, 8) or length < 5:
                raise ValueError(f"Invalid GRIB2 section {section}, length {length}")
            if stream.tell() + length - 5 > end - 4:
                raise ValueError("Section exceeds GRIB2 envelope")
            counts[section] += 1
            stream.seek(length - 5, 1)
        if stream.tell() != end - 4 or stream.read(4) != b"7777":
            raise ValueError("Missing or misplaced GRIB2 end marker")
        if counts[1] != 1 or counts[3] < 1 or not counts[4]:
            raise ValueError("Missing mandatory GRIB2 sections")
        if any(counts[n] != counts[4] for n in (5, 6, 7)):
            raise ValueError("Inconsistent GRIB2 field-section counts")
        fields_per_envelope[counts[4]] += 1
        sections.update(counts)
        messages += 1
    if stream.tell() != size or not messages:
        raise ValueError("Incomplete or empty GRIB2 file")
    return {
        "physical_messages": messages,
        "field_sections": sections[4],
        "section_counts": dict(sorted(sections.items())),
        "fields_per_envelope": dict(sorted(fields_per_envelope.items())),
    }


def selftest():
    # Synthetic framing only: not a meteorologically valid GRIB record.
    group = b"".join((5).to_bytes(4, "big") + bytes([i]) for i in (4, 5, 6, 7))
    payload = b"".join((5).to_bytes(4, "big") + bytes([i]) for i in (1, 3)) + group * 2
    raw = b"GRIB" + bytes([0, 0, 0, 2]) + (20 + len(payload)).to_bytes(8, "big") + payload + b"7777"
    assert scan(io.BytesIO(raw), len(raw))["field_sections"] == 2
    for bad in (raw[:-1], raw[:-4] + b"0000", b"XXXX" + raw[4:]):
        try:
            scan(io.BytesIO(bad), len(bad))
        except ValueError:
            pass
        else:
            raise AssertionError("Corrupt frame was accepted")


def inspect(path):
    import eccodes as ec
    import numpy as np

    sigkeys = (
        "discipline",
        "parameterCategory",
        "parameterNumber",
        "shortName",
        "name",
        "units",
        "typeOfLevel",
        "level",
        "typeOfFirstFixedSurface",
        "scaleFactorOfFirstFixedSurface",
        "scaledValueOfFirstFixedSurface",
        "productDefinitionTemplateNumber",
        "stepType",
        "stepUnits",
        "dataRepresentationTemplateNumber",
        "gridDefinitionTemplateNumber",
        "centre",
        "subCentre",
        "tablesVersion",
        "localTablesVersion",
        "significanceOfReferenceTime",
        "gridType",
        "Ni",
        "Nj",
        "numberOfPoints",
        "scanningMode",
        "latitudeOfFirstGridPointInDegrees",
        "longitudeOfFirstGridPointInDegrees",
        "latitudeOfLastGridPointInDegrees",
        "longitudeOfLastGridPointInDegrees",
        "iDirectionIncrementInDegrees",
        "jDirectionIncrementInDegrees",
    )
    timekeys = (
        "dataDate",
        "dataTime",
        "forecastTime",
        "startStep",
        "endStep",
        "validityDate",
        "validityTime",
        "indicatorOfUnitOfTimeRange",
    )

    def get(handle, key):
        if not ec.codes_is_defined(handle, key) or ec.codes_is_missing(handle, key):
            return None
        return ec.codes_get(handle, key)

    groups = {}
    count = 0
    decoded_values = 0
    duplicate_keys = 0
    seen = set()
    ec.codes_grib_multi_support_on()
    try:
        with path.open("rb") as stream:
            while (handle := ec.codes_grib_new_from_file(stream)) is not None:
                try:
                    signature = {key: get(handle, key) for key in sigkeys}
                    timing = {key: get(handle, key) for key in timekeys}
                    gid = json.dumps(signature, sort_keys=True, allow_nan=False)
                    key = (gid, json.dumps(timing, sort_keys=True, allow_nan=False))
                    duplicate_keys += key in seen
                    seen.add(key)
                    if gid not in groups:
                        groups[gid] = {
                            "descriptor": signature,
                            "times": [],
                            "fields": 0,
                            "decoded_cells": 0,
                            "missing_cells": 0,
                            "nonfinite_cells": 0,
                            "minimum": None,
                            "maximum": None,
                            "number_of_missing_disagreements": 0,
                        }
                    g = groups[gid]
                    g["fields"] += 1
                    g["times"].append(timing)
                    count += 1
                    # Decode every field on the surface only, one array at a time.
                    if "_Lsurf_" in path.name:
                        values = np.asarray(ec.codes_get_values(handle), dtype=float)
                        pts = signature["numberOfPoints"]
                        if pts is not None and len(values) != pts:
                            raise ValueError("Decoded point count differs from grid point count")
                        missing = np.zeros(len(values), dtype=bool)
                        if get(handle, "bitmapPresent") == 1:
                            bitmap = np.asarray(ec.codes_get_array(handle, "bitmap"))
                            if bitmap.shape != values.shape:
                                raise ValueError("Bitmap size differs from field size")
                            missing = bitmap == 0
                        known_missing = get(handle, "numberOfMissing")
                        m = int(missing.sum())
                        if known_missing is not None and m != known_missing:
                            g["number_of_missing_disagreements"] += 1
                        nonfinite = (~np.isfinite(values)) & ~missing
                        present = values[~missing & ~nonfinite]
                        g["decoded_cells"] += len(values)
                        decoded_values += len(values)
                        g["missing_cells"] += m
                        g["nonfinite_cells"] += int(nonfinite.sum())
                        if len(present) and not g["number_of_missing_disagreements"]:
                            lo, hi = float(present.min()), float(present.max())
                            g["minimum"] = lo if g["minimum"] is None else min(g["minimum"], lo)
                            g["maximum"] = hi if g["maximum"] is None else max(g["maximum"], hi)
                finally:
                    ec.codes_release(handle)
    finally:
        ec.codes_grib_multi_support_off()
    entries = []
    for _, g in sorted(groups.items()):
        # Full timing support per signature, but suppress repeated identical metadata.
        # Upper-air groups remain separate by level and variable.
        unique = {json.dumps(t, sort_keys=True): t for t in g.pop("times")}
        times = list(unique.values())
        if g["number_of_missing_disagreements"]:
            g["minimum"] = g["maximum"] = None
        g["distinct_time_keys"] = len(times)
        g["time_support"] = {k: sorted({t[k] for t in times if t[k] is not None}) for k in timekeys}
        entries.append(g)
    return {
        "eccodes_fields": count,
        "duplicate_descriptor_time_keys": duplicate_keys,
        "decoded_surface_values": decoded_values,
        "groups": entries,
    }


def main():
    selftest()
    if digest(SAMPLE) != RAW_SHA or digest(Path(str(SAMPLE) + ".metadata.json")) != META_SHA:
        raise ValueError("Original sample or metadata fingerprint differs")
    before = digest(SAMPLE)
    import eccodes as ec
    import numpy as np

    result = {
        "scope": "PUBLIC_MSM_SAMPLE_ONLY_NOT_HISTORICAL_AVAILABILITY",
        "python": sys.version.split()[0],
        "eccodes_python": ec.__version__,
        "eccodes_library": ec.codes_get_api_version(),
        "numpy": np.__version__,
        "raw_sha256": before,
        "metadata_sha256": META_SHA,
        "members": [],
    }
    with tempfile.TemporaryDirectory(prefix="heatshield-c9-") as temp, zipfile.ZipFile(SAMPLE) as z:
        names = [entry.filename for entry in z.infolist() if not entry.is_dir()]
        if sorted(names) != sorted(MEMBERS):
            raise ValueError("Unexpected archive members")
        for name, size in MEMBERS.items():
            if z.getinfo(name).file_size != size:
                raise ValueError("Unexpected uncompressed member size")
            path = Path(temp) / Path(name).name
            with z.open(name) as source, path.open("xb") as dest:
                shutil.copyfileobj(source, dest)
            with path.open("rb") as binary:
                physical = scan(binary, size)
            details = inspect(path)
            result["members"].append(
                {
                    "name": name,
                    "size_bytes": size,
                    "sha256": digest(path),
                    "binary_framing": physical,
                    **details,
                    "field_counts_match": physical["field_sections"] == details["eccodes_fields"],
                }
            )
            path.unlink()
    if digest(SAMPLE) != before or digest(Path(str(SAMPLE) + ".metadata.json")) != META_SHA:
        raise ValueError("Source modified during inspection")
    result["raw_unchanged"] = True
    print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        print("Synthetic binary framing self-test: PASS")
    else:
        main()
