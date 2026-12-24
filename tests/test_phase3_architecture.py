"""Guard the dependency direction used by the first processing slice."""

import ast
from pathlib import Path


def test_first_slice_dependency_boundaries() -> None:
    package = Path(__file__).resolve().parents[1] / "src" / "japan_heatshield"
    for layer, allowed in (
        ("domain", {"domain"}),
        ("scientific", {"domain", "scientific"}),
        ("infrastructure", {"domain", "scientific", "application", "infrastructure"}),
    ):
        for path in (package / layer).rglob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Import):
                    imports = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    assert node.level == 0, f"Use explicit package imports in {path}"
                    imports = [node.module or ""]
                else:
                    continue
                for name in imports:
                    parts = name.split(".")
                    assert parts[0] != "scripts", f"Production depends on research: {path}"
                    if parts[0] == "japan_heatshield" and len(parts) > 1:
                        assert parts[1] in allowed, f"Forbidden layer dependency: {path}: {name}"
