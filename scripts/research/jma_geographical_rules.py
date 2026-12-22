"""Pure geographical correspondence rules for JMA surface references."""

from collections.abc import Mapping
from enum import StrEnum


class MappingStatus(StrEnum):
    """Distinguish established and unresolved geographical assignments."""

    MAPPED = "MAPPED"
    OUTSIDE_DOMAIN = "OUTSIDE_DOMAIN"
    UNRESOLVED = "UNRESOLVED"


# Exact historical representations observed in smaster.index.
HOKKAIDO_REGION_LABELS = frozenset(
    {
        "宗谷支庁",
        "宗谷総合",
        "留萌支庁",
        "留萌振興",
        "上川支庁",
        "上川総合",
        "網走支庁",
        "オホーツ",
        "石狩支庁",
        "石狩振興",
        "空知支庁",
        "空知総合",
        "後志支庁",
        "後志総合",
        "胆振支庁",
        "胆振総合",
        "日高支庁",
        "日高振興",
        "渡島支庁",
        "渡島総合",
        "檜山支庁",
        "檜山振興",
        "十勝支庁",
        "十勝総合",
        "釧路支庁",
        "釧路総合",
        "根室支庁",
        "根室振興",
    }
)


def classify_region(
    region: str,
    prefectures_by_name: Mapping[str, int],
) -> tuple[MappingStatus, int | None]:
    """Resolve an established source label without guessing geography."""

    if region == "南極":
        return MappingStatus.OUTSIDE_DOMAIN, None

    prefecture_name = "北海道" if region in HOKKAIDO_REGION_LABELS else region

    code = prefectures_by_name.get(prefecture_name)

    if code is None:
        return MappingStatus.UNRESOLVED, None

    return MappingStatus.MAPPED, code
