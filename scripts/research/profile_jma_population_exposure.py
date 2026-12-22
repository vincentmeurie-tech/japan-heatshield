"""Profile conditional population-weighted exposure in the Tokyo 2020 pilot."""

import gzip
import json
from collections import defaultdict
from datetime import date, timedelta
from hashlib import file_digest, sha256
from math import fsum
from pathlib import Path
from typing import TypedDict

from scripts.research.estat_population_rules import GeodeticDatum
from scripts.research.jma_acquisition_rules import expected_dates
from scripts.research.jma_observation_rules import FIELD_NAMES
from scripts.research.jma_population_exposure_rules import (
    MESH_RADIUS_BOUND_KM,
    Assignment,
    DailySupport,
    StationLocation,
    assign_population,
    summarize_population_support,
)
from scripts.research.jma_quality_rules import assess_measurement, assess_station_day
from scripts.research.profile_estat_population import inspect_population_archive
from scripts.research.research_io import json_bytes, write_new
from scripts.research.run_estat_population_profile import DATUM_RESOURCE_PAIRS, TERRITORIAL_OUTPUT

ASSOCIATION = Path("data/raw/jma/observations/daily/historical/association")
OUTPUT = Path("artifacts/research/estat/mesh/2020/pilot/population-exposure.json")
TERRITORIAL_SHA256 = "632e3a8fca7039335a66a839d1968f66f6e4ab7e3f526473caaa6f0f3a9b1df1"


class Observation(TypedDict):
    """Preserve historical identity and jointly eligible vectors."""

    version_id: str
    primary: tuple[float, ...] | None
    sensitivity: tuple[float, ...] | None


def summarize_days(days: list[DailySupport]) -> dict[str, object]:
    """Describe coverage and differences on conditional and full support."""
    coverage = [day["coverage"] for day in days]
    conditional: dict[str, list[float]] = {field: [] for field in FIELD_NAMES}
    complete: dict[str, list[float]] = {field: [] for field in FIELD_NAMES}
    for day in days:
        weighted, unweighted = day["weighted_available"], day["unweighted"]
        if weighted is None or unweighted is None:
            continue
        for field, a, b in zip(FIELD_NAMES, weighted, unweighted, strict=True):
            delta = abs(a - b)
            conditional[field].append(delta)
            if day["weighted_full_population"] is not None:
                complete[field].append(delta)

    def profile(values: list[float]) -> dict[str, int | float] | None:
        if not values:
            return None
        return {
            "count": len(values),
            "mean_absolute_difference": round(fsum(values) / len(values), 4),
            "maximum_absolute_difference": round(max(values), 4),
        }

    return {
        "coverage": {
            "minimum": min(coverage),
            "mean": fsum(coverage) / len(coverage),
            "full_support_days": sum(value == 1 for value in coverage),
            "zero_support_days": sum(value == 0 for value in coverage),
        },
        "weighted_vs_unweighted": {key: profile(values) for key, values in conditional.items()},
        "weighted_vs_unweighted_full_population_support": {
            key: profile(values) for key, values in complete.items()
        },
    }


def publish_report(output: Path, report: object) -> Path:
    """Preserve the first published deterministic report."""
    raw = json_bytes(report)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        write_new(output, raw)
    except FileExistsError:
        if output.read_bytes() != raw:
            raise ValueError(f"Existing population exposure report differs: {output}") from None
    return output


def run_pilot(root: Path) -> Path:
    """Verify inputs and produce retrospective comparisons under two quality policies."""
    territory_raw = (root / TERRITORIAL_OUTPUT).read_bytes()
    if sha256(territory_raw).hexdigest() != TERRITORIAL_SHA256:
        raise ValueError("Unexpected territorial pilot report.")
    territory = json.loads(territory_raw)

    resources = [
        after
        for _, after in DATUM_RESOURCE_PAIRS
        if after.scope == "prefecture" and after.scope_code == "13"
    ]
    if len(resources) != 1:
        raise ValueError("Expected the calibrated Tokyo population resource.")
    resource = resources[0]
    if resource.datum != GeodeticDatum.JGD2011 or resource.reference_year != 2020:
        raise ValueError("Unexpected population reference.")
    source = resource.source
    population_path = root / source.relative_path
    population_profile, populations = inspect_population_archive(
        population_path.read_bytes(),
        expected_sha256=source.sha256,
        scope=resource.scope,
        scope_code=resource.scope_code,
        reference_year=resource.reference_year,
        datum=resource.datum,
    )
    if population_profile != territory["prefecture"]["profile"]:
        raise ValueError("Population differs from the territorial pilot.")
    sidecar = population_path.with_name(population_path.name + ".metadata.json")
    if sha256(sidecar.read_bytes()).hexdigest() != source.metadata_sha256:
        raise ValueError("Population acquisition metadata digest mismatch.")

    association = root / ASSOCIATION
    association_raw = (association / "association-report.json").read_bytes()
    association_report = json.loads(association_raw)
    reference_raw = (association / association_report["reference_file"]).read_bytes()
    if sha256(reference_raw).hexdigest() != association_report["reference_file_sha256"]:
        raise ValueError("Station reference digest mismatch.")
    observation_path = association / association_report["data_file"]
    with observation_path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != association_report["data_sha256"]:
            raise ValueError("Station observation digest mismatch.")

    reference = json.loads(reference_raw)
    versions = {
        row["station_version_id"]: row
        for row in reference["records"]
        if row["prefecture_code"] == "13"
    }
    dates = expected_dates(2020, 2020)
    expected = {
        day.isoformat(): {
            version_id
            for version_id, row in versions.items()
            if row["valid_from"] <= day.isoformat()
            and (row["valid_to_exclusive"] is None or day.isoformat() < row["valid_to_exclusive"])
        }
        for day in dates
    }
    daily: dict[str, list[Observation]] = defaultdict(list)
    digest = sha256()
    with gzip.open(observation_path, "rb") as stream:
        for line in stream:
            digest.update(line)
            row = json.loads(line)
            day = row["period_start"]
            if row["prefecture_code"] != "13" or not day.startswith("2020-"):
                continue
            version_id = row["station_version_id"]
            station = versions[version_id]
            if (
                day not in expected
                or version_id not in expected[day]
                or station["source_station_id"] != row["source_station_id"]
                or station["station_id"] != row["station_id"]
                or row["period_end_exclusive"]
                != (date.fromisoformat(day) + timedelta(days=1)).isoformat()
            ):
                raise ValueError("Invalid historical Tokyo station-day identity.")

            flags = row["quality_flags"]
            assessments = tuple(
                assess_measurement(row[field], flags[field]["source_quality_code"])
                for field in FIELD_NAMES
            )
            primary, sensitivity = assess_station_day(assessments)
            if (
                row["primary_quality_eligible"] is not primary
                or row["sensitivity_quality_eligible"] is not sensitivity
            ):
                raise ValueError("Invalid observation eligibility.")
            values = tuple(float(row[field]) for field in FIELD_NAMES) if sensitivity else None
            daily[day].append(
                {
                    "version_id": version_id,
                    "primary": values if primary else None,
                    "sensitivity": values,
                }
            )

    if digest.hexdigest() != association_report["uncompressed_sha256"] or set(daily) != set(
        expected
    ):
        raise ValueError("Unexpected observation digest or temporal domain.")

    assignments: dict[tuple[str, ...], Assignment] = {}
    primary_days: list[DailySupport] = []
    sensitivity_days: list[DailySupport] = []
    rows = []
    for day, observations in sorted(daily.items()):
        key = tuple(sorted(item["version_id"] for item in observations))
        if (
            len(key) != len(set(key))
            or set(key) != expected[day]
            or len({versions[item]["source_station_id"] for item in key}) != len(key)
        ):
            raise ValueError(f"Unexpected Tokyo network on {day}.")
        if key not in assignments:
            assignments[key] = assign_population(
                populations,
                [
                    StationLocation(
                        version_id,
                        versions[version_id]["latitude"],
                        versions[version_id]["longitude"],
                    )
                    for version_id in key
                ],
            )
        weights = assignments[key]["weights"]
        primary_values = {
            item["version_id"]: value
            for item in observations
            if (value := item["primary"]) is not None
        }
        sensitivity_values = {
            item["version_id"]: value
            for item in observations
            if (value := item["sensitivity"]) is not None
        }
        primary_summary = summarize_population_support(weights, primary_values)
        sensitivity_summary = summarize_population_support(weights, sensitivity_values)
        primary_days.append(primary_summary)
        sensitivity_days.append(sensitivity_summary)
        rows.append(
            {
                "date": day,
                "station_versions": key,
                "primary": primary_summary,
                "sensitivity": sensitivity_summary,
            }
        )

    return publish_report(
        root / OUTPUT,
        {
            "scope": "TOKYO_2020_EXPLORATORY_ONLY",
            "datum_compatibility": "ASSUMED_NOT_ESTABLISHED",
            "historical_availability_established": False,
            "population_reference_date": "2020-10-01",
            "population_profile": population_profile,
            "population_source_sha256": source.sha256,
            "territorial_report_sha256": TERRITORIAL_SHA256,
            "association_report_sha256": sha256(association_raw).hexdigest(),
            "mesh_radius_bound_km": MESH_RADIUS_BOUND_KM,
            "fields": FIELD_NAMES,
            "assignments": [
                {"station_versions": key, **assignment}
                for key, assignment in sorted(assignments.items())
            ],
            "primary": summarize_days(primary_days),
            "sensitivity": summarize_days(sensitivity_days),
            "daily": rows,
        },
    )


if __name__ == "__main__":
    print(run_pilot(Path.cwd()))
