"""Pure planning and validation rules for JMA historical acquisition."""

import csv
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from io import StringIO
from unicodedata import normalize
from urllib.parse import urlencode

FIRST_YEAR = 2008
LAST_YEAR = 2026
MAX_STATIONS_PER_BATCH = 6

ELEMENT_CODES = ("201", "202", "203", "605")

ELEMENT_NAMES = (
    "平均気温(℃)",
    "最高気温(℃)",
    "最低気温(℃)",
    "平均湿度(％)",
)

QUALITY_CODES = frozenset({"0", "1", "2", "4", "5", "8"})

# Explicit institutional name correspondences.
# Historical identifiers:
# https://www.data.jma.go.jp/suishin/jyouhou/pdf/499.pdf
# Tateno:
# https://www.data.jma.go.jp/stats/etrn/index.php?block_no=47646&prec_no=40
# Nikko:
# https://www.data.jma.go.jp/stats/etrn/view/annually_s.php?block_no=47690&prec_no=41
# Minamidaito:
# https://www.data.jma.go.jp/stats/etrn/index.php?block_no=47945&prec_no=91
CSV_STATION_ALIASES = {
    "つくば(館野)": ("館野", "646"),
    "奥日光(日光)": ("日光", "690"),
    "南大東(南大東島)": ("南大東島", "945"),
}


@dataclass(frozen=True, slots=True)
class Station:
    """A station selected from the reconciled reference network."""

    source_id: str
    international_id: str
    prefecture_code: str

    @property
    def http_id(self) -> str:
        """Return the candidate identifier used by the download service."""
        return f"s{self.international_id}"


@dataclass(frozen=True, slots=True)
class Batch:
    """An acquisition unit over an explicitly defined station domain."""

    number: int
    stations: tuple[Station, ...]
    first_year: int = FIRST_YEAR
    last_year: int = LAST_YEAR

    def __post_init__(self) -> None:
        if self.number < 1:
            raise ValueError("Invalid batch number.")

        if not 1 <= len(self.stations) <= MAX_STATIONS_PER_BATCH:
            raise ValueError("Invalid batch station count.")

        if not FIRST_YEAR <= self.first_year <= self.last_year <= LAST_YEAR:
            raise ValueError("Invalid acquisition years.")

        if len({station.source_id for station in self.stations}) != len(self.stations):
            raise ValueError("Duplicate station identity within batch.")

        if len({station.http_id for station in self.stations}) != len(self.stations):
            raise ValueError("Duplicate HTTP station identifier within batch.")

    @property
    def identifier(self) -> str:
        """Return a deterministic identifier within the acquisition plan."""
        return f"batch-{self.number:04d}"


@dataclass(frozen=True, slots=True)
class BatchInspection:
    """Retain the validated physical representation of a CSV resource."""

    report: dict[str, object]
    dates: tuple[date, ...]
    rows: tuple[tuple[str, ...], ...]
    station_headers: tuple[dict[str, str], ...]


def select_stations(
    stable_by_prefecture: Mapping[str, Sequence[str]],
    international_ids: Mapping[str, str],
) -> tuple[Station, ...]:
    """Associate stable historical identities with international identifiers."""
    stations: list[Station] = []
    observed_ids: set[str] = set()
    observed_international_ids: set[str] = set()

    for prefecture_code, station_ids in stable_by_prefecture.items():
        if prefecture_code not in {f"{code:02d}" for code in range(1, 48)}:
            raise ValueError(f"Invalid prefecture code: {prefecture_code!r}")

        if not station_ids:
            raise ValueError(f"Empty station domain: {prefecture_code}")

        for source_id in station_ids:
            if len(source_id) != 3 or not source_id.isascii() or not source_id.isdigit():
                raise ValueError(f"Invalid surface station identifier: {source_id!r}")

            if source_id in observed_ids:
                raise ValueError(f"Duplicate station assignment: {source_id}")

            international_id = international_ids.get(source_id)

            if (
                international_id is None
                or len(international_id) != 5
                or not international_id.isascii()
                or not international_id.isdigit()
                or international_id[-3:] != source_id
            ):
                raise ValueError(f"Unresolved international identifier: {source_id}")

            if international_id in observed_international_ids:
                raise ValueError(f"Duplicate international identifier: {international_id}")

            observed_ids.add(source_id)
            observed_international_ids.add(international_id)

            stations.append(
                Station(
                    source_id=source_id,
                    international_id=international_id,
                    prefecture_code=prefecture_code,
                )
            )

    if not stations:
        raise ValueError("Empty acquisition network.")

    return tuple(
        sorted(
            stations,
            key=lambda station: (
                station.prefecture_code != "13",
                station.prefecture_code,
                station.source_id,
            ),
        )
    )


def expected_dates(first_year: int, last_year: int) -> tuple[date, ...]:
    """Construct the inclusive April-September acquisition calendar."""
    if not FIRST_YEAR <= first_year <= last_year <= LAST_YEAR:
        raise ValueError("Invalid acquisition years.")

    return tuple(
        date(year, 4, 1) + timedelta(days=offset)
        for year in range(first_year, last_year + 1)
        for offset in range((date(year, 10, 1) - date(year, 4, 1)).days)
    )


def plan_batches(
    stations: tuple[Station, ...],
    batch_size: int = MAX_STATIONS_PER_BATCH,
) -> tuple[Batch, ...]:
    """Partition an ordered station domain without loss or duplication."""
    if not stations:
        raise ValueError("Empty acquisition network.")

    if not 1 <= batch_size <= MAX_STATIONS_PER_BATCH:
        raise ValueError("Unsupported batch size.")

    if len({station.source_id for station in stations}) != len(stations):
        raise ValueError("Duplicate station identity in acquisition network.")

    if len({station.http_id for station in stations}) != len(stations):
        raise ValueError("Duplicate HTTP identifier in acquisition network.")

    return tuple(
        Batch(
            number=number,
            stations=stations[offset : offset + batch_size],
        )
        for number, offset in enumerate(
            range(0, len(stations), batch_size),
            start=1,
        )
    )


def request_body(batch: Batch) -> bytes:
    """Construct the empirically calibrated JMA form representation."""
    parameters = {
        "stationNumList": json.dumps(
            [station.http_id for station in batch.stations],
            separators=(",", ":"),
        ),
        "aggrgPeriod": "1",
        "elementNumList": json.dumps(
            [[code, ""] for code in ELEMENT_CODES],
            separators=(",", ":"),
        ),
        "interAnnualType": "2",
        "ymdList": json.dumps(
            [
                str(batch.first_year),
                str(batch.last_year),
                "4",
                "9",
                "1",
                "30",
            ],
            separators=(",", ":"),
        ),
        "option": '{"list":["obs"],"nyear":0}',
        "downloadFlag": "true",
        "rmkFlag": "1",
        "disconnectFlag": "1",
        "youbiFlag": "0",
        "fukenFlag": "1",
        "kijiFlag": "0",
        "csvFlag": "1",
        "jikantaiFlag": "0",
        "jikantaiList": "[]",
        "ymdLiteral": "1",
    }

    return urlencode(parameters).encode("ascii")


def normalize_station_name(value: str) -> str:
    """Normalize documented textual station-name representations."""
    return "".join(normalize("NFKC", value).split())


def resolve_csv_station_name(
    name: str,
    station_name_index: Mapping[str, frozenset[str]],
) -> str:
    """Resolve a CSV label through established institutional correspondences."""
    normalized_name = normalize_station_name(name)

    candidates = station_name_index.get(
        normalized_name,
        frozenset(),
    )

    alias = CSV_STATION_ALIASES.get(normalized_name)

    if alias is not None:
        reference_name, expected_id = alias

        reference_candidates = station_name_index.get(
            normalize_station_name(reference_name),
            frozenset(),
        )

        if reference_candidates != frozenset({expected_id}):
            raise ValueError(f"Unverified station alias: {name!r}")

        if candidates - {expected_id}:
            raise ValueError(f"Conflicting station alias: {name!r}")

        candidates = reference_candidates

    if len(candidates) != 1:
        raise ValueError(f"Unresolved or ambiguous CSV station name: {name!r}")

    return next(iter(candidates))


def inspect_batch_csv(
    raw: bytes,
    batch: Batch,
    station_name_index: Mapping[str, frozenset[str]],
) -> BatchInspection:
    """Inspect acquisition identity, structure and expected daily coverage."""
    rows = list(
        csv.reader(
            StringIO(raw.decode("cp932"), newline=""),
            strict=True,
        )
    )

    dates = expected_dates(batch.first_year, batch.last_year)
    width = 1 + 12 * len(batch.stations)

    if len(rows) != 7 + len(dates):
        raise ValueError("Unexpected acquisition row count.")

    if len(rows[0]) != 1 or rows[1]:
        raise ValueError("Unexpected CSV preamble.")

    timestamp_prefix = "ダウンロードした時刻："

    if not rows[0][0].startswith(timestamp_prefix):
        raise ValueError("Missing source download timestamp.")

    source_timestamp = datetime.strptime(
        rows[0][0][len(timestamp_prefix) :],
        "%Y/%m/%d %H:%M:%S",
    )

    if any(len(row) != width for row in rows[2:]):
        raise ValueError("Unexpected acquisition column count.")

    if rows[4][0] != "年月日" or any(rows[5]):
        raise ValueError("Unexpected CSV header structure.")

    if any(rows[index][0] for index in (2, 3, 5, 6)):
        raise ValueError("Unexpected leading header field.")

    observed_ids: list[str] = []
    station_headers: list[dict[str, str]] = []

    for offset in range(1, width, 12):
        region = rows[2][offset]
        name = rows[3][offset]

        source_id = resolve_csv_station_name(
            name,
            station_name_index,
        )

        if not region or rows[2][offset : offset + 12] != [region] * 12:
            raise ValueError("Inconsistent source region header.")

        if rows[3][offset : offset + 12] != [name] * 12:
            raise ValueError("Inconsistent source station header.")

        for element_index, element in enumerate(ELEMENT_NAMES):
            index = offset + 3 * element_index

            if rows[4][index : index + 3] != [element] * 3:
                raise ValueError(f"Unexpected meteorological element: {element}")

            if rows[6][index : index + 3] != ["", "品質情報", "均質番号"]:
                raise ValueError("Unexpected measurement triplet.")

        observed_ids.append(source_id)

        station_headers.append(
            {
                "source_station_id": source_id,
                "csv_station_name": name,
                "csv_region": region,
            }
        )

    if len(observed_ids) != len(set(observed_ids)):
        raise ValueError("Duplicate station in acquisition response.")

    if set(observed_ids) != {station.source_id for station in batch.stations}:
        raise ValueError("Unexpected acquisition station domain.")

    missing_homogeneity = 0

    for expected, row in zip(dates, rows[7:], strict=True):
        observed = datetime.strptime(row[0], "%Y/%m/%d").date()

        if observed != expected:
            raise ValueError(f"Unexpected observation date: {observed}")

        for index in range(1, width, 3):
            quality = row[index + 1]
            segment = row[index + 2]

            if quality not in QUALITY_CODES:
                raise ValueError(f"Missing or unrecognized quality information: {quality!r}")

            if not segment:
                missing_homogeneity += 1
            elif not segment.isascii() or not segment.isdigit():
                raise ValueError(f"Invalid homogeneity representation: {segment!r}")

        report: dict[str, object] = {
            "source_download_timestamp": source_timestamp.isoformat(),
            "observation_dates": len(dates),
            "station_days": len(dates) * len(batch.stations),
            "measurement_slots": (len(dates) * len(batch.stations) * len(ELEMENT_CODES)),
            "columns": width,
            "station_headers": station_headers,
            "missing_homogeneity_fields": missing_homogeneity,
        }

    return BatchInspection(
        report=report,
        dates=dates,
        rows=tuple(tuple(row) for row in rows[7:]),
        station_headers=tuple(station_headers),
    )


def validate_batch_csv(
    raw: bytes,
    batch: Batch,
    station_name_index: Mapping[str, frozenset[str]],
) -> dict[str, object]:
    """Return the structural validation report for an acquisition."""
    return inspect_batch_csv(raw, batch, station_name_index).report
