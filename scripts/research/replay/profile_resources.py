"""Measure existing local footprint and preserve input integrity, without training."""

import hashlib
import json
import os
import platform
import shutil
from pathlib import Path

JOINT = Path("artifacts/research/feasibility/joint-support-profile.json")
PIN = "30d1974ef02afc2a40d6f9bc160e410aaec09399b48eb51314b231fd5e19307d"
TERMS = Path("data/raw/feasibility/terms")
NAMES = (
    "pdl-japanese",
    "pdl-english",
    "fdma-terms",
    "jma-terms",
    "estat-terms",
    "statistics-bureau-terms",
    "moe-wbgt-terms",
    "mlit-terms",
    "mlit-faq",
)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def measure(path):
    require(path.is_dir(), f"Missing directory: {path}")
    files = 0
    size = 0
    for p in path.rglob("*"):
        if p.is_file() and not p.is_symlink():
            files += 1
            size += p.stat().st_size
    return {"files": files, "logical_bytes": size}


def main():
    require(digest(JOINT) == PIN, "C10 report changed")
    report = json.loads(JOINT.read_text(encoding="utf-8-sig"))
    pins = report["input_sha256"]
    require(len(pins) == 24, "Unexpected input inventory")
    for p, sha in pins.items():
        require(digest(Path(p)) == sha, f"Source changed: {p}")
    print("C10 report and 24 input fingerprints: PASS")
    references = []
    for name in NAMES:
        p = TERMS / (name + ".html")
        sidecar = Path(str(p) + ".metadata.json")
        if not (p.exists() and sidecar.exists()):
            references.append(
                {"relative_path": p.relative_to(TERMS).as_posix(), "state": "MISSING"}
            )
            continue
        meta = json.loads(sidecar.read_text(encoding="utf-8-sig"))
        sha = digest(p)
        require(
            sha == meta["sha256"].lower()
            and p.stat().st_size == meta["size_bytes"]
            and meta["http_status"] == 200,
            f"Terms snapshot changed: {p}",
        )
        references.append(
            {
                "relative_path": p.relative_to(TERMS).as_posix(),
                "state": "PRESERVED",
                "requested_url": meta["requested_url"],
                "effective_url": meta["effective_url"],
                "sha256": sha,
                "metadata_sha256": digest(sidecar),
                "size_bytes": meta["size_bytes"],
            }
        )
    groups = {}
    for root in (Path("data/raw"), Path("artifacts")):
        groups[root.as_posix()] = {
            "total": measure(root),
            "immediate_subdirectories": {
                p.name: measure(p)
                for p in sorted(root.iterdir())
                if p.is_dir() and not p.is_symlink()
            },
        }
    usage = shutil.disk_usage(Path.cwd())
    result = {
        "scope": "LOCAL_RESEARCH_FOOTPRINT_NOT_MODEL_BENCHMARK",
        "python": platform.python_version(),
        "logical_cpu_count": os.cpu_count(),
        "storage": groups,
        "virtual_environment": measure(Path(".venv")),
        "workspace_disk_free_bytes": usage.free,
        "workspace_disk_total_bytes": usage.total,
        "verified_c10_input_count": len(pins),
        "c10_report_sha256": PIN,
        "terms_resources": references,
    }
    for p, sha in pins.items():
        require(digest(Path(p)) == sha, f"Source changed during inspection: {p}")
    require(digest(JOINT) == PIN, "C10 report changed during inspection")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
