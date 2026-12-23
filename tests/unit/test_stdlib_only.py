"""AST tests enforcing INV-MON-DEP-01 (stdlib-only core) and INV-MON-DEP-02 ([otel] isolation)."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

SRC_ROOT = Path(__file__).resolve().parents[2] / "src" / "ed_monitor"
ALLOWED_STDLIB = sys.stdlib_module_names | {"ed_monitor", "__future__"}


def _top_level_imports(py_file: Path) -> set[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module is not None:
            imports.add(node.module.split(".")[0])
    return imports


def test_core_is_stdlib_only() -> None:
    violations: list[str] = []
    for py_file in sorted(SRC_ROOT.rglob("*.py")):
        mods = _top_level_imports(py_file)
        allowed = set(ALLOWED_STDLIB)
        if py_file.name == "otlp_sink.py":
            allowed.add("opentelemetry")
        disallowed = sorted(mods - allowed)
        if disallowed:
            violations.append(f"{py_file.relative_to(SRC_ROOT)}: {disallowed}")

    assert not violations, f"INV-MON-DEP-01/02 violated: {violations}"
