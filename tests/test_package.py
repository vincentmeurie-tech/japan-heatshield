from importlib import import_module
from importlib.metadata import version


def test_package_is_importable() -> None:
    package = import_module("japan_heatshield")

    assert package.__name__ == "japan_heatshield"


def test_package_has_version_metadata() -> None:
    installed_version = version("japan-heatshield")

    assert installed_version
