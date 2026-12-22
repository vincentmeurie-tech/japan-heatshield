"""Discover and acquire FDMA historical workbooks."""

import argparse
import json
import re
import time
from datetime import UTC, datetime
from hashlib import file_digest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
from zipfile import ZipFile, is_zipfile

ARCHIVE_URL = "https://www.fdma.go.jp/disaster/heatstroke/post4.html"

ROOT = Path("data/raw/fdma")
MANIFEST_PATH = ROOT / "acquisition-inventory.json"

EXPECTED_YEARS = set(range(2008, 2027))

FILENAME_PATTERN = re.compile(
    r"heatstroke003_data_([hr])(\d+)(?:_\d+)?\.xlsx",
    re.IGNORECASE,
)

USER_AGENT = "JapanHeatShield/0.1 (research data acquisition)"


class ArchiveLinkParser(HTMLParser):
    """Extract spreadsheet links from the institutional archive."""

    def __init__(self) -> None:
        super().__init__()
        self.links: set[str] = set()

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        if tag != "a":
            return

        href = dict(attrs).get("href")

        if href:
            url = urljoin(ARCHIVE_URL, href)

            if urlparse(url).path.lower().endswith(".xlsx"):
                self.links.add(url)


def utc_now() -> str:
    """Return a timezone-aware UTC timestamp."""
    return datetime.now(UTC).isoformat()


def sha256(path: Path) -> str:
    """Calculate the SHA-256 digest of a local file."""
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def filename_from_url(url: str) -> str:
    """Extract the original filename from a resource URL."""
    return Path(urlparse(url).path).name


def identify_year(filename: str) -> int | None:
    """Convert a Japanese era identifier to a Gregorian year."""
    match = FILENAME_PATTERN.fullmatch(filename)

    if match is None:
        return None

    era, raw_year = match.groups()
    era_year = int(raw_year)

    if era_year < 1:
        raise ValueError(f"Invalid era year: {filename}")

    if era.lower() == "h":
        if era_year > 31:
            raise ValueError(f"Invalid Heisei year: {filename}")
        return 1988 + era_year

    return 2018 + era_year


def discover_resources() -> dict[int, str]:
    """Discover annual workbook URLs from the official archive."""
    request = Request(
        ARCHIVE_URL,
        headers={"User-Agent": USER_AGENT},
    )

    with urlopen(request, timeout=60) as response:
        encoding = response.headers.get_content_charset() or "utf-8"
        html = response.read().decode(encoding)

    parser = ArchiveLinkParser()
    parser.feed(html)

    resources: dict[int, str] = {}

    for url in sorted(parser.links):
        parsed = urlparse(url)

        if parsed.scheme != "https" or parsed.hostname != "www.fdma.go.jp":
            continue

        filename = filename_from_url(url)
        year = identify_year(filename)

        if year is None:
            continue

        if year in resources:
            raise ValueError(
                f"Multiple resources discovered for {year}: {resources[year]} and {url}"
            )

        resources[year] = url

    missing = EXPECTED_YEARS - resources.keys()
    unexpected = resources.keys() - EXPECTED_YEARS

    if missing or unexpected:
        raise ValueError(
            f"Archive inventory mismatch. "
            f"Missing={sorted(missing)}, "
            f"Unexpected={sorted(unexpected)}"
        )

    return dict(sorted(resources.items()))


def validate_xlsx(path: Path) -> None:
    """Check that the resource is an intact XLSX container."""
    if not is_zipfile(path):
        raise ValueError(f"Invalid ZIP container: {path}")

    with ZipFile(path) as archive:
        required_entries = {
            "[Content_Types].xml",
            "xl/workbook.xml",
        }

        if not required_entries.issubset(archive.namelist()):
            raise ValueError(f"Invalid XLSX structure: {path}")

        corrupted_entry = archive.testzip()

        if corrupted_entry is not None:
            raise ValueError(f"Corrupted XLSX entry: {corrupted_entry}")


def acquire_resource(
    year: int,
    url: str,
) -> dict[str, object]:
    """Acquire one resource without replacing an existing file."""
    filename = filename_from_url(url)
    destination = ROOT / filename

    acquired_at: str | None = None

    if destination.exists():
        validate_xlsx(destination)
        acquisition_status = "reused_local"

    else:
        temporary = destination.with_suffix(".xlsx.part")

        request = Request(
            url,
            headers={"User-Agent": USER_AGENT},
        )

        try:
            with (
                urlopen(request, timeout=120) as response,
                temporary.open("wb") as stream,
            ):
                while chunk := response.read(65536):
                    stream.write(chunk)

            validate_xlsx(temporary)
            temporary.rename(destination)

            acquired_at = utc_now()
            acquisition_status = "downloaded"

        finally:
            temporary.unlink(missing_ok=True)

    digest = sha256(destination)

    print(
        f"{year} | {acquisition_status:12} | {destination.stat().st_size:>10,} bytes | {filename}"
    )

    return {
        "year": year,
        "source_url": url,
        "filename": filename,
        "local_path": destination.as_posix(),
        "size_bytes": destination.stat().st_size,
        "sha256": digest,
        "acquisition_status": acquisition_status,
        "acquired_at": acquired_at,
        "inspected_at": utc_now(),
    }


def main() -> None:
    """Discover and optionally acquire annual FDMA resources."""
    parser = argparse.ArgumentParser(description="Investigate FDMA historical resources.")

    parser.add_argument(
        "--download",
        action="store_true",
        help="Download missing annual resources.",
    )

    args = parser.parse_args()
    resources = discover_resources()

    print(f"Archive: {ARCHIVE_URL}")
    print(f"Annual resources discovered: {len(resources)}")

    for year, url in resources.items():
        print(f"{year}: {url}")

    if not args.download:
        return

    ROOT.mkdir(parents=True, exist_ok=True)

    records = []

    for year, url in resources.items():
        record = acquire_resource(year, url)
        records.append(record)

        if record["acquisition_status"] == "downloaded":
            time.sleep(1)

    manifest = {
        "source": "FDMA",
        "archive_url": ARCHIVE_URL,
        "generated_at": utc_now(),
        "resource_count": len(records),
        "resources": records,
    }

    MANIFEST_PATH.write_text(
        json.dumps(
            manifest,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print(f"\nInventory: {MANIFEST_PATH}")
    print(f"Resources available: {len(records)}")


if __name__ == "__main__":
    main()
