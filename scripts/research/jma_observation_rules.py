"""Pure daily JMA observation representation and normalisation rules."""

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import date, timedelta

from scripts.research.jma_acquisition_rules import (
    ELEMENT_NAMES,
    Batch,
    BatchInspection,
    Station,
)
from scripts.research.jma_quality_rules import (
    QualityAssessment,
    assess_measurement,
    assess_station_day,
)

FIELD_NAMES = (
    "temperature_mean_c",
    "temperature_max_c",
    "temperature_min_c",
    "relative_humidity_pct",
)


@dataclass(frozen=True, slots=True)
class DailyMeasurement:
    """Represent one inspected meteorological measurement."""

    element: str
    raw_value: str
    value: float | None
    quality: str
    homogeneity: str
    source_column: int


@dataclass(frozen=True, slots=True)
class DailyStationObservation:
    """Represent one inspected daily station record."""

    observation_date: date
    region: str
    station_name: str
    source_row: int
    measurements: tuple[DailyMeasurement, ...]


@dataclass(frozen=True, slots=True)
class StationDay:
    """A validated measurement vector and its resolved source identity."""

    station: Station
    observation: DailyStationObservation
    primary_eligible: bool
    sensitivity_eligible: bool


def parse_station_day(
    station: Station,
    region: str,
    name: str,
    observed_date: date,
    source_row: int,
    row: Sequence[str],
    offset: int,
) -> StationDay:
    """Interpret one station block of a structurally validated CSV row."""
    measurements: list[DailyMeasurement] = []
    assessments: list[QualityAssessment] = []

    for element_index, element in enumerate(ELEMENT_NAMES):
        index = offset + 3 * element_index
        raw, code, segment = row[index : index + 3]

        try:
            value = float(raw) if raw else None
            assessment = assess_measurement(value, code)

            if segment and (not segment.isascii() or not segment.isdigit() or int(segment) <= 0):
                raise ValueError("Invalid source homogeneity number.")

        except ValueError as exc:
            raise ValueError(
                f"{station.source_id}, {observed_date}, column {index + 1}: {exc}"
            ) from exc

        measurements.append(
            DailyMeasurement(
                element,
                raw,
                value,
                code,
                segment,
                index + 1,
            )
        )
        assessments.append(assessment)

    mean, maximum, minimum, humidity = (item.value for item in measurements)

    if minimum is not None and maximum is not None:
        if minimum > maximum:
            raise ValueError(f"{station.source_id}, {observed_date}: reversed temperature bounds.")

        if mean is not None and not minimum <= mean <= maximum:
            raise ValueError(f"{station.source_id}, {observed_date}: mean outside bounds.")

    if humidity is not None and not 0 <= humidity <= 100:
        raise ValueError(f"{station.source_id}, {observed_date}: humidity outside bounds.")

    primary, sensitivity = assess_station_day(tuple(assessments))

    return StationDay(
        station=station,
        observation=DailyStationObservation(
            observed_date,
            region,
            name,
            source_row,
            tuple(measurements),
        ),
        primary_eligible=primary,
        sensitivity_eligible=sensitivity,
    )


def iter_station_days(
    batch: Batch,
    inspection: BatchInspection,
) -> Iterator[StationDay]:
    """Traverse validated source columns in their actual response order."""
    stations = {station.source_id: station for station in batch.stations}

    for source_row, (observed_date, row) in enumerate(
        zip(inspection.dates, inspection.rows, strict=True),
        start=8,
    ):
        for index, header in enumerate(inspection.station_headers):
            yield parse_station_day(
                stations[header["source_station_id"]],
                header["csv_region"],
                header["csv_station_name"],
                observed_date,
                source_row,
                row,
                1 + 12 * index,
            )


def normalize_station_day(
    day: StationDay,
    source_resource: str,
    resource_sha256: str,
    download_timestamp: str,
) -> dict[str, object]:
    """Preserve values, source quality and cell lineage before station version resolution."""
    observation = day.observation

    values: dict[str, float | None] = {}
    quality_flags: dict[str, dict[str, object]] = {}

    for field, measurement in zip(
        FIELD_NAMES,
        observation.measurements,
        strict=True,
    ):
        values[field] = measurement.value

        quality_flags[field] = {
            "source_quality_code": measurement.quality,
            "source_homogeneity_number": measurement.homogeneity,
            "source_element": measurement.element,
            "source_value": measurement.raw_value,
            "source_column": measurement.source_column,
        }

    return {
        "station_network": "JMA:SURFACE",
        "source_station_id": day.station.source_id,
        "planned_prefecture_code": day.station.prefecture_code,
        "period_start": observation.observation_date.isoformat(),
        "period_end_exclusive": (observation.observation_date + timedelta(days=1)).isoformat(),
        **values,
        "quality_flags": quality_flags,
        "primary_quality_eligible": day.primary_eligible,
        "sensitivity_quality_eligible": day.sensitivity_eligible,
        "available_at": None,
        "source_metadata": {
            "observation_resource": source_resource,
            "observation_sha256": resource_sha256,
            "source_download_timestamp": download_timestamp,
            "source_row": observation.source_row,
            "source_region": observation.region,
            "source_station_name": observation.station_name,
        },
    }
