"""Offline forecast archive profiling against the preserved acquisition snapshot."""

from pathlib import Path
from typing import cast
from urllib.parse import parse_qs, urlparse

from scripts.research.moe_forecast_resources import RESOURCES
from scripts.research.moe_forecast_rules import (
    Forecast,
    compare_responses,
    parse_response,
    summarize,
)
from scripts.research.profile_moe_wbgt import ROOT, publish_report, read_source

OUTPUT = Path("artifacts/research/moe/wbgt/forecast/pilot/forecast-profile.json")


def run_profile(repo: Path) -> Path:
    profiles: dict[str, object] = {}
    sources: dict[str, object] = {}
    responses: dict[str, list[Forecast]] = {}
    for relative, raw_hash, metadata_hash, stations, start, end in RESOURCES:
        raw, provenance = read_source(
            repo / ROOT, f"forecast/{relative}", (raw_hash, metadata_hash)
        )
        metadata = cast(dict[str, object], provenance["acquisition_metadata"])
        url = urlparse(str(metadata["requested_url"]))
        params = parse_qs(url.query, strict_parsing=True)
        mode = "3" if start == end else "1"
        expected = {
            "location_type": ["1"],
            "date_search_type": [mode],
            "wbgt_nos": sorted(str(s) for s in stations),
        }
        if start == end:
            expected["forecast_origin_date"] = [start.strftime("%Y%m%d%H%M%S")]
        else:
            expected["range_date_from"] = [start.strftime("%Y%m%d%H%M%S")]
            expected["range_date_to"] = [end.strftime("%Y%m%d%H%M%S")]
        params["wbgt_nos"] = sorted(params.get("wbgt_nos", []))
        if url.path != "/api/v1/getForecastData" or params != expected:
            raise ValueError(f"Unexpected forecast acquisition request: {relative}")
        rows = parse_response(raw)
        responses[relative] = rows
        sources[relative] = provenance
        profiles[relative] = summarize(rows, stations, start, end)
    a = responses["2026/pilot/august-origin.json"]
    b = responses["2026/pilot/tokyo-august-range.json"]
    all_rows = [row for rows in responses.values() for row in rows]
    report = {
        "scope": "MOE_WBGT_FORECAST_ARCHIVE_PILOT_ONLY",
        "source_clock": "JST_ASSUMED_NOT_ESTABLISHED",
        "forecast_value_scaling": "TENTHS_C_ASSUMED_NOT_ESTABLISHED_RAW_RETAINED",
        "flag_semantics": "NOT_ESTABLISHED",
        "historical_availability": "NOT_ESTABLISHED",
        "candidate_valid_time_grid": "EMPIRICAL_THREE_HOUR_GRID_TO_DAY_PLUS_THREE_MIDNIGHT",
        "sources": sources,
        "profiles": profiles,
        "origin_range_comparison": compare_responses(a, b),
        "total_response_records": len(all_rows),
        "distinct_station_issue_valid_keys": len({row.key for row in all_rows}),
    }
    return publish_report(repo / OUTPUT, report)


if __name__ == "__main__":
    print(run_profile(Path.cwd()))
