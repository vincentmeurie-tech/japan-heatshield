"""Profile statistical discontinuities in JMA surface observations."""

import csv
import io
import json
from collections import Counter
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
from pathlib import Path

ROOT = Path("data/raw/jma/reference")
SOURCE = ROOT / "discnt_sfc.csv"
REPORT = ROOT / "surface-discontinuity-profile.json"

SOURCE_SHA256 = "738b5616c1907d8702735cd9ec72dba177e749402c79456f4402d9668ca37ee1"

EXPECTED_FIELD_COUNT = 171
EXPECTED_RECORD_COUNT = 2701

STUDY_START = date(2008, 1, 1)
STUDY_END = date(2026, 12, 17)

ELEMENTS = {
    "5": "mean_temperature",
    "6": "maximum_temperature",
    "7": "minimum_temperature",
    "20": "relative_humidity",
    "21": "vapour_pressure",
    "65": "temperature_03h",
    "66": "temperature_06h",
    "71": "temperature_21h",
    "72": "temperature_24h",
    "26": "mean_wind_speed",
    "35": "sunshine_duration",
    "40": "precipitation",
    "57": "solar_radiation",
}

KNOWN_EVENT_CODES = frozenset(
    {
        "01",
        "10",
        "11",
        "21",
        "22",
        "23",
        "24",
        "25",
        "26",
        "27",
        "30",
        "31",
        "32",
        "33",
        "34",
        "35",
        "90",
        "99",
    }
)

KNOWN_CONTINUITY_CODES = frozenset({"0", "1", "2", "3", "4", "5", "8", "9"})


@dataclass(frozen=True, slots=True)
class SurfaceDiscontinuity:
    """Represent a documented statistical event."""

    source_line: int
    station_id: str
    event_date: date
    event_code: str
    element_codes: tuple[str, ...]
    description: str


def resolve_element_positions(
    header: list[str],
) -> dict[str, int]:
    """Resolve selected elements from the institutional header."""
    positions: dict[str, int] = {}

    for element_id in ELEMENTS:
        matches = [
            index
            for index, value in enumerate(header)
            if value.strip() == element_id and 5 <= index < EXPECTED_FIELD_COUNT - 1
        ]

        if len(matches) != 1:
            raise ValueError(f"Ambiguous or missing element: {element_id}")

        positions[element_id] = matches[0]

    return positions


def parse_record(
    row: list[str],
    source_line: int,
    positions: dict[str, int],
) -> SurfaceDiscontinuity:
    """Interpret one event without altering source codes."""
    if len(row) != EXPECTED_FIELD_COUNT:
        raise ValueError(f"Unexpected field count at line {source_line}.")

    station_id = row[0].strip()

    if len(station_id) != 5 or not station_id.isascii() or not station_id.isdigit():
        raise ValueError(f"Invalid station identifier at line {source_line}.")

    try:
        event_date = date(
            int(row[1]),
            int(row[2]),
            int(row[3]),
        )
    except ValueError as error:
        raise ValueError(f"Invalid event date at line {source_line}.") from error

    return SurfaceDiscontinuity(
        source_line=source_line,
        station_id=station_id,
        event_date=event_date,
        event_code=row[4].strip(),
        element_codes=tuple(row[positions[element_id]].strip() for element_id in ELEMENTS),
        description=row[-1],
    )


def load_events() -> list[SurfaceDiscontinuity]:
    """Verify and interpret the documented source resource."""
    raw = SOURCE.read_bytes()

    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Unexpected surface discontinuity fingerprint.")

    # Shift-JIS is explicitly specified by JMA.
    text = raw.decode("shift_jis", errors="strict")

    reader = csv.reader(
        io.StringIO(text, newline=""),
        strict=True,
    )

    element_header = next(reader)
    name_header = next(reader)
    identity_header = next(reader)

    if any(
        len(header) != EXPECTED_FIELD_COUNT
        for header in (
            element_header,
            name_header,
            identity_header,
        )
    ):
        raise ValueError("Unexpected header structure.")

    if element_header[0] != "要素番号":
        raise ValueError("Unexpected element identifier header.")

    if name_header[0] != "要素名":
        raise ValueError("Unexpected element name header.")

    if identity_header[:5] != [
        "地点番号",
        "年",
        "月",
        "日",
        "区分",
    ]:
        raise ValueError("Unexpected event identity header.")

    positions = resolve_element_positions(element_header)

    events = [
        parse_record(row, source_line, positions) for source_line, row in enumerate(reader, start=4)
    ]

    if len(events) != EXPECTED_RECORD_COUNT:
        raise ValueError("Unexpected event record count.")

    return events


def profile_identity(
    events: list[SurfaceDiscontinuity],
) -> dict[str, object]:
    """Characterize event identifiers without deduplication."""
    keys = Counter(
        (
            event.station_id,
            event.event_date,
            event.event_code,
        )
        for event in events
    )

    repeated = [
        {
            "station_id": station_id,
            "date": event_date.isoformat(),
            "event_code": event_code,
            "occurrences": count,
        }
        for (station_id, event_date, event_code), count in sorted(keys.items())
        if count > 1
    ]

    station_dates = Counter((event.station_id, event.event_date) for event in events)

    return {
        "distinct_station_ids": len({event.station_id for event in events}),
        "first_event_date": min(event.event_date for event in events).isoformat(),
        "last_event_date": max(event.event_date for event in events).isoformat(),
        "repeated_candidate_keys": repeated,
        "station_dates_with_multiple_events": sum(count > 1 for count in station_dates.values()),
    }


def profile_codes(
    events: list[SurfaceDiscontinuity],
) -> dict[str, object]:
    """Characterize event and element code distributions."""
    event_counts = Counter(event.event_code for event in events)

    element_counts = {
        name: dict(sorted(Counter(event.element_codes[index] for event in events).items()))
        for index, name in enumerate(ELEMENTS.values())
    }

    unknown_event_codes = sorted(set(event_counts) - KNOWN_EVENT_CODES)

    unknown_element_codes = sorted(
        {code for event in events for code in event.element_codes} - KNOWN_CONTINUITY_CODES
    )

    return {
        "record_count": len(events),
        "event_codes": dict(sorted(event_counts.items())),
        "element_codes": element_counts,
        "unknown_event_codes": unknown_event_codes,
        "unknown_element_codes": unknown_element_codes,
    }


def profile_relevant_events(
    events: list[SurfaceDiscontinuity],
) -> list[dict[str, object]]:
    """Retain events with non-zero selected element codes."""
    relevant: list[dict[str, object]] = []

    for event in events:
        findings = {
            name: code
            for name, code in zip(
                ELEMENTS.values(),
                event.element_codes,
                strict=True,
            )
            if code != "0"
        }

        if not findings:
            continue

        relevant.append(
            {
                "source_line": event.source_line,
                "station_id": event.station_id,
                "date": event.event_date.isoformat(),
                "event_code": event.event_code,
                "element_findings": findings,
                "description": event.description,
            }
        )

    return relevant


def main() -> None:
    """Execute the statistical discontinuity investigation."""
    events = load_events()

    study_events = [event for event in events if STUDY_START <= event.event_date <= STUDY_END]

    identity = profile_identity(events)
    historical_codes = profile_codes(events)
    study_codes = profile_codes(study_events)

    relevant_events = profile_relevant_events(study_events)

    report = {
        "source": SOURCE.name,
        "source_sha256": SOURCE_SHA256,
        "encoding": "shift_jis",
        "record_count": len(events),
        "study_start": STUDY_START.isoformat(),
        "study_end": STUDY_END.isoformat(),
        "selected_elements": ELEMENTS,
        "identity": identity,
        "historical_codes": historical_codes,
        "study_period_codes": study_codes,
        "study_period_relevant_events": relevant_events,
    }

    REPORT.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print("=== SURFACE DISCONTINUITY PROFILE ===")
    print(f"Historical event records: {len(events)}")

    print(f"Distinct station identifiers: {identity['distinct_station_ids']}")

    print(f"Study-period event records: {len(study_events)}")

    print(f"Study-period records with selected findings: {len(relevant_events)}")

    print("\nELEMENT | CODE DISTRIBUTION")

    for index, name in enumerate(ELEMENTS.values()):
        counts = Counter(event.element_codes[index] for event in study_events)

        print(f"{name} | {dict(sorted(counts.items()))}")

    print(f"\nUnknown event codes: {historical_codes['unknown_event_codes']}")

    print(f"Unknown selected element codes: {historical_codes['unknown_element_codes']}")

    print(f"\nReport: {REPORT}")


if __name__ == "__main__":
    main()
