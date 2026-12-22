import subprocess
import sys
from importlib import import_module
from importlib.metadata import version


def test_package_is_importable() -> None:
    package = import_module("japan_heatshield")

    assert package.__name__ == "japan_heatshield"


def test_package_has_version_metadata() -> None:
    installed_version = version("japan-heatshield")

    assert installed_version


def test_package_import_is_silent() -> None:
    result = subprocess.run(
        [sys.executable, "-c", "import japan_heatshield"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout == ""
    assert result.stderr == ""
