"""Discover and validate Automation Kit patterns and run their default fixtures."""

from __future__ import annotations

import csv
import importlib.util
import json
from pathlib import Path
from typing import Any

from auto_kit.models import PatternResult
from auto_kit.paths import EXPECTED_PATTERNS, PATTERNS_ROOT
from auto_kit.workflow_schema import WorkflowJSON


def discover_patterns(base_path: str | Path | None = None) -> list[Path]:
    """List patterns with manifests in the package or an explicit directory."""
    base = PATTERNS_ROOT if base_path is None else Path(base_path)
    return sorted(p.parent for p in base.glob("*/workflow.json") if p.is_file())


def validation_paths(base_path: str | Path | None = None) -> list[Path]:
    """Include incomplete patterns so a missing manifest cannot hide a failure."""
    base = PATTERNS_ROOT if base_path is None else Path(base_path)
    paths = {base / name for name in EXPECTED_PATTERNS} if base == PATTERNS_ROOT else set()
    for path in base.glob("*"):
        artefacts = ("workflow.json", "fixtures", "python")
        if path.is_dir() and any((path / item).exists() for item in artefacts):
            paths.add(path)
    return sorted(paths)


def load_workflow_json(pattern_path: str | Path) -> WorkflowJSON:
    """Load and validate a pattern's workflow.json file."""
    path = Path(pattern_path) / "workflow.json"
    return WorkflowJSON.model_validate_json(path.read_bytes())


def _check_input(path: Path, pattern_name: str) -> None:
    if path.suffix == ".csv":
        with path.open(newline="", encoding="utf-8") as source:
            rows = csv.reader(source, strict=True)
            header = next(rows, [])
            if header.count("email") != 1:
                raise ValueError("Expected one email column")
            for row in rows:
                if row and len(row) != len(header):
                    raise ValueError(f"Unexpected column count on line {rows.line_num}")
        return

    data = json.loads(path.read_text(encoding="utf-8"))
    if pattern_name in {"email-parser", "lead-enrichment", "slack-alerts", "webhook-router"}:
        if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
            raise ValueError("Expected a JSON array of records")
    elif not isinstance(data, dict):
        raise ValueError("Expected a JSON object")


def _inspect_pattern(path: Path) -> tuple[list[str], dict[str, Any]]:
    """Read the fixture contract without importing or executing the pattern."""
    issues: list[str] = []
    expected: dict[str, Any] = {}
    input_file = "fixtures/input.csv" if path.name == "csv-to-crm" else "fixtures/input.json"
    required = (
        "workflow.json",
        input_file,
        "fixtures/expected_output.json",
        "python/main.py",
        "README.md",
    )
    for name in required:
        file = path / name
        if not file.is_file():
            issues.append(f"Missing required file: {name}")
            continue
        try:
            if name == "workflow.json":
                load_workflow_json(path)
            elif name == input_file:
                _check_input(file, path.name)
            elif name == "fixtures/expected_output.json":
                data = json.loads(file.read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    raise ValueError("Expected a JSON object")
                expected = data
        except (OSError, ValueError, csv.Error) as exc:
            issues.append(f"Invalid {name}: {exc}")
    if not any(test.is_file() for test in (path / "python").glob("test_*.py")):
        issues.append("Missing test file: python/test_*.py")
    return issues, expected


def validate_pattern(pattern_path: str | Path) -> list[str]:
    """Check the files, workflow graph and fixture formats without running Python."""
    issues, _ = _inspect_pattern(Path(pattern_path))
    return issues


def run_pattern_module(pattern_path: str | Path, fixture_name: str = "default") -> PatternResult:
    """Run a trusted pattern and compare the result with its default expected output."""
    path = Path(pattern_path)
    result = PatternResult(pattern_name=path.name, fixture_name=fixture_name)
    if fixture_name != "default":
        result.errors = [f"Unknown fixture: {fixture_name}"]
        return result

    result.errors, result.expected_output = _inspect_pattern(path)
    if result.errors:
        return result

    main_py = path / "python" / "main.py"
    spec = importlib.util.spec_from_file_location(f"{path.name}_main", main_py)
    if spec is None or spec.loader is None:
        result.errors = [f"Could not load module from {main_py}"]
        return result
    try:
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        if not callable(getattr(module, "run", None)):
            result.errors = [f"run() function not found in {main_py}"]
            return result
        output = module.run(pattern_path=str(path))
        if not isinstance(output, dict):
            raise ValueError("run() must return a dictionary")
    except Exception as exc:
        result.errors = [f"Pattern execution failed: {exc}"]
        return result

    result.actual_output = output
    result.passed = output == result.expected_output
    if not result.passed:
        result.errors = ["Output mismatch"]
    return result
