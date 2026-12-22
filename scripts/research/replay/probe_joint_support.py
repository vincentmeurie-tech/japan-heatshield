"""Offline cross-source support audit, not a feature dataset or a backtest."""

import gzip
import hashlib
import json
import math
import sys
from collections import Counter
from datetime import date
from pathlib import Path

FDMA = Path("data/raw/fdma")
JMA = Path("data/raw/jma/observations/daily/historical/prefecture-indicators")
POPULATION = Path("artifacts/research/estat/prefecture-population/population-profile.json")
OUTPUT = Path("artifacts/research/feasibility/joint-support-profile.json")
POP_SHA = "f309cefa6c761e3ad19e996e386617f589917ab92d5ddc72035e1a6e0a4c04b8"
CODES = {f"{i:02}" for i in range(1, 48)}
POLICIES = ("primary", "sensitivity")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def support_summary(expected, targets, weather, demographic):
    """Report each stage with its own denominator; never impute a missing key."""
    present = expected & targets.keys()
    result = {
        "expected": len(expected),
        "reported_targets": len(present),
        "missing_or_inadmissible_targets": len(expected - present),
        "reported_transports": sum(targets[k] for k in present),
    }
    for policy in POLICIES:
        supported = expected & weather[policy]
        joint = present & supported
        result[policy] = {
            "weather_supported": len(supported),
            "joint_target_weather": len(joint),
            "target_weather_excluded": len(present - joint),
            "transports_excluded_by_weather": sum(targets[k] for k in present - joint),
            "zero_targets_excluded_by_weather": sum(targets[k] == 0 for k in present - joint),
            "with_same_reference_year_population": len(joint & demographic["same_year"]),
            "with_prior_documented_release_candidate": len(joint & demographic["prior_release"]),
            "with_established_population_availability": len(joint & demographic["available"]),
        }
    return result


def selftest():
    expected = {("01", "2020-06-01"), ("02", "2020-06-01"), ("03", "2020-06-01")}
    a, b, c = sorted(expected)
    targets = {a: 0, b: 5}
    weather = {"primary": {a, c}, "sensitivity": {a, b, c}}
    dem = {"same_year": {a, b, c}, "prior_release": {a}, "available": set()}
    r = support_summary(expected, targets, weather, dem)
    require(r["missing_or_inadmissible_targets"] == 1, "Missing target not identified")
    require(r["primary"]["joint_target_weather"] == 1, "Wrong intersection")
    require(r["primary"]["transports_excluded_by_weather"] == 5, "Wrong excluded demand")
    require(r["sensitivity"]["joint_target_weather"] == 2, "Wrong sensitivity")
    require(r["sensitivity"]["with_prior_documented_release_candidate"] == 1, "Wrong vintage")
    require(r["primary"]["with_established_population_availability"] == 0, "Inferred availability")


def fdma_targets(snapshot):
    # Reuse the already audited source interpretation, including archive-wide duplicates.
    from scripts.research import inspect_fdma as f
    from scripts.research.fdma_validation_rules import expected_monthly_keys, is_valid_count

    previous = read(FDMA / "historical-validation-report.json")
    reference = FDMA / f.REFERENCE
    codes = f.load_reference(reference)
    require(codes == frozenset(range(1, 48)), "Unexpected FDMA geography")
    snapshots = {reference: digest(reference)}
    require(snapshots[reference] == previous["reference_sha256"], "FDMA reference changed")
    audits = []
    fingerprints = {}
    expected = set()
    for year in range(2008, 2027):
        path = FDMA / f.annual_filename(year)
        sha = digest(path)
        require(sha == previous["annual_sha256"][str(year)], f"FDMA fingerprint changed: {year}")
        snapshots[path] = sha
        fingerprints[year] = sha
        cached = f.open_workbook(path, data_only=True)
        try:
            raw = f.open_workbook(path, data_only=False)
            try:
                months = set()
                for sheet in cached.worksheets:
                    match = f.SHEET_PATTERN.fullmatch(sheet.title)
                    require(match is not None and int(match[1]) == year, "Invalid worksheet")
                    month = int(match[2])
                    require(
                        month in f.collection_months(year) and month not in months,
                        "Invalid or duplicated month",
                    )
                    months.add(month)
                    expected.update(
                        (f"{c:02}", d.isoformat())
                        for c, d in expected_monthly_keys(year, month, codes)
                    )
                    audits.append(
                        f.inspect_sheet(
                            sheet,
                            raw[sheet.title],
                            filename=path.name,
                            fingerprint=sha,
                            year=year,
                            month=month,
                            codes=codes,
                        )
                    )
                require(months == set(f.collection_months(year)), "Missing FDMA sheets")
            finally:
                raw.close()
        finally:
            cached.close()
        print(f"FDMA source keys inspected: {year}", flush=True)

    audit = f.summarize(audits, fingerprints, snapshots[reference])
    require(json.loads(json.dumps(audit)) == previous, "FDMA historical report not reproduced")
    require(
        not audit["baseline_failures"] and audit["reference_matches_baseline"],
        "FDMA baseline failed",
    )
    records = [r for a in audits for r in a.records]
    multiplicity = Counter(r.key for r in records)
    targets = {
        (f"{r.key[0]:02}", r.key[1].isoformat()): r.total
        for r in records
        if r.in_domain and multiplicity[r.key] == 1 and is_valid_count(r.total)
    }
    require(len(expected) == 122153 and len(targets) == 120262, "FDMA national baseline differs")
    require(targets.keys() <= expected, "Unexpected admissible target key")
    snapshot.update(snapshots)
    return expected, targets


def jma_support(expected, snapshot):
    from scripts.research.jma_acquisition_rules import expected_dates
    from scripts.research.jma_observation_rules import FIELD_NAMES

    profile = read(JMA / "indicator-profile.json")
    require(profile["scope"] == "PREFECTURAL_NETWORK_DESCRIPTIVE_INVESTIGATION", "JMA scope")
    path = JMA / "prefecture-days.jsonl.gz"
    require(
        profile["data_file"] == path.name and profile["data_sha256"] == digest(path),
        "JMA compressed fingerprint differs",
    )
    snapshot[path] = profile["data_sha256"]
    seen = set()
    collection = set()
    weather = {p: set() for p in POLICIES}
    unc = hashlib.sha256()
    with gzip.open(path, "rb") as stream:
        for line in stream:
            unc.update(line)
            row = json.loads(line)
            key = row["prefecture_code"], row["period_start"]
            require(key[0] in CODES and key not in seen, "Invalid or duplicate JMA key")
            date.fromisoformat(key[1])
            seen.add(key)
            on_calendar = key in expected
            require(row["fdma_collection_date"] is on_calendar, "FDMA/JMA calendar discrepancy")
            if on_calendar:
                collection.add(key)
            for policy in POLICIES:
                entry = row["policies"][policy]
                count = entry["joint_count"]
                require(type(count) is int and 0 <= count <= row["expected_stations"], "JMA count")
                require(set(entry["joint"]) == set(FIELD_NAMES), "Weather field set")
                for field in FIELD_NAMES:
                    summary = entry["joint"][field]
                    value = summary["mean"]
                    require(summary["count"] == count, "Inconsistent joint count")
                    require(
                        (value is None and count == 0)
                        or (type(value) in (int, float) and math.isfinite(value) and count > 0),
                        "Inconsistent JMA vector",
                    )
                if count > 0:
                    weather[policy].add(key)
    require(
        seen == {(code, day.isoformat()) for code in CODES for day in expected_dates(2008, 2026)},
        "JMA full domain mismatch",
    )
    require(collection == expected, "Missing JMA collection domain")
    require(unc.hexdigest() == profile["uncompressed_sha256"], "JMA logical fingerprint differs")
    require(weather["primary"] <= weather["sensitivity"], "Inconsistent policy support")
    require(
        [len(weather[p] & expected) for p in POLICIES] == [122059, 122131],
        "JMA national support baseline differs",
    )
    return weather


def population_support(expected):
    require(digest(POPULATION) == POP_SHA, "Population report fingerprint differs")
    p = read(POPULATION)
    require(
        p["scope"] == "PREFECTURAL_POPULATION_INVESTIGATION"
        and p["historical_availability_established"] is False,
        "Unexpected population scope",
    )
    require(p["unit"] == "THOUSAND_PERSONS", "Unexpected demographic units")
    years = {}
    for entry in p["annual"]:
        year = entry["reference_year"]
        require(year not in years, "Duplicate annual vintage")
        require(entry["reference_date"] == f"{year}-10-01", "Unexpected reference date")
        require(entry["available_at"] is None, "Unexpected vintage eligibility")
        entries = entry["records"]
        require(
            len(entries) == 47 and {e["code"] for e in entries} == CODES, "Population geography"
        )
        require(
            all(type(e["counts"]["total"]) is int and e["counts"]["total"] > 0 for e in entries),
            "Population denominator invalid",
        )
        years[year] = entry
    require(set(years) == set(range(2006, 2026)), "Unexpected annual population years")
    starts = {
        year: min(day for _, day in expected if day.startswith(str(year)))
        for year in range(2008, 2027)
    }
    vintages = {}
    for year, start in starts.items():
        # Date-only conservative screen, NOT evidence of the exact archived version.
        candidates = [
            y
            for y, e in years.items()
            if y < year
            and e["reference_date"] < start
            and e["documented_publication_date"] is not None
            and e["documented_publication_date"] < start
        ]
        latest = max(candidates, default=None)
        vintages[year] = {
            "season_start": start,
            "same_year_reference": years[year]["reference_date"] if year in years else None,
            "latest_prior_reference_year_with_documented_release": latest,
            "documented_publication_date": years[latest]["documented_publication_date"]
            if latest is not None
            else None,
            "exact_historical_version_available": False,
        }
    return {
        "same_year": {k for k in expected if int(k[1][:4]) in years},
        "prior_release": {
            k
            for k in expected
            if vintages[int(k[1][:4])]["latest_prior_reference_year_with_documented_release"]
            is not None
        },
        "available": set(),
    }, vintages


def main():
    selftest()
    tracked = [
        FDMA / "historical-validation-report.json",
        JMA / "indicator-profile.json",
        POPULATION,
    ]
    snapshot = {p: digest(p) for p in tracked}
    sys.path.insert(0, str(Path.cwd()))
    expected, targets = fdma_targets(snapshot)
    weather = jma_support(expected, snapshot)
    demographic, vintages = population_support(expected)
    report = {
        "scope": "CROSS_SOURCE_RETROSPECTIVE_SUPPORT_NOT_DATASET_ACCEPTANCE",
        "availability": "NO_OPERATIONAL_FORECAST_ELIGIBILITY_ESTABLISHED",
        "population_vintage_note": (
            "Date-only candidate screening; not established exact-version availability."
        ),
        "national": support_summary(expected, targets, weather, demographic),
        "annual": {
            str(y): support_summary(
                {k for k in expected if k[1].startswith(str(y))}, targets, weather, demographic
            )
            for y in range(2008, 2027)
        },
        "prefectures": {
            c: support_summary({k for k in expected if k[0] == c}, targets, weather, demographic)
            for c in sorted(CODES)
        },
        "population_vintages": vintages,
        "input_sha256": {p.as_posix(): h for p, h in sorted(snapshot.items())},
    }
    for path, sha in snapshot.items():
        require(digest(path) == sha, f"Source changed during inspection: {path}")
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    if OUTPUT.exists():
        require(OUTPUT.read_bytes() == raw, "Existing report conflicts")
        print("Existing report reproduced: PASS")
    else:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with OUTPUT.open("xb") as stream:
            stream.write(raw)
    print(
        json.dumps(
            {
                k: report[k]
                for k in ("scope", "availability", "national", "annual", "population_vintages")
            },
            indent=2,
        )
    )
    print("Source fingerprints unchanged: PASS")
    print(f"Report: {OUTPUT}")
    print(f"SHA256: {digest(OUTPUT)}")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
        print("Synthetic domain and availability checks: PASS")
    else:
        main()
