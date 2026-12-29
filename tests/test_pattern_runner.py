"""Tests for pattern runner and fixture loading."""

import json
import shutil

import pytest

from auto_kit.fixtures import load_csv, load_json, load_json_lines, save_json
from auto_kit.models import PatternResult
from auto_kit.paths import EXPECTED_PATTERNS, PATTERNS_ROOT
from auto_kit.pattern_runner import (
    discover_patterns,
    run_pattern_module,
    validate_pattern,
    validation_paths,
)


class TestFixtures:
    def test_load_json(self, tmp_path):
        fp = tmp_path / "test.json"
        save_json(fp, {"key": "value"})
        assert load_json(fp) == {"key": "value"}

    def test_load_json_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_json("/nonexistent/file.json")

    def test_load_csv(self, tmp_path):
        fp = tmp_path / "test.csv"
        fp.write_text("name,email\nAlice,alice@test.com\nBob,bob@test.com\n")
        rows = load_csv(fp)
        assert len(rows) == 2
        assert rows[0]["name"] == "Alice"

    def test_load_json_lines(self, tmp_path):
        fp = tmp_path / "test.jsonl"
        fp.write_text('{"a": 1}\n{"b": 2}\n')
        data = load_json_lines(fp)
        assert len(data) == 2
        assert data[0]["a"] == 1

    def test_save_json_creates_dir(self, tmp_path):
        nested = tmp_path / "sub" / "out.json"
        save_json(nested, {"ok": True})
        assert nested.exists()


class TestPatternRunner:
    def test_validate_pattern_missing_files(self, tmp_path):
        issues = validate_pattern(tmp_path)
        assert len(issues) > 0
        assert any("Missing required file" in i for i in issues)

    def test_validate_pattern_valid(self, tmp_path):
        pattern_dir = tmp_path / "test-pattern"
        pattern_dir.mkdir()
        (pattern_dir / "fixtures").mkdir()
        (pattern_dir / "python").mkdir()

        # Create valid workflow.json
        with open(pattern_dir / "workflow.json", "w") as f:
            json.dump({"name": "Test", "nodes": [{"name": "N1", "type": "noOp"}]}, f)

        (pattern_dir / "fixtures/input.json").write_text("{}")
        with open(pattern_dir / "fixtures/expected_output.json", "w") as f:
            json.dump({"result": "ok"}, f)

        # Create main.py
        with open(pattern_dir / "python/main.py", "w") as f:
            f.write("def run(pattern_path=None):\n    return {'result': 'ok'}\n")

        # Create test_main.py
        with open(pattern_dir / "python/test_main.py", "w") as f:
            f.write("def test_placeholder():\n    assert True\n")

        # Create README
        with open(pattern_dir / "README.md", "w") as f:
            f.write("# Test Pattern\n")

        issues = validate_pattern(pattern_dir)
        assert issues == []

    def test_discover_patterns_empty(self, tmp_path):
        assert discover_patterns(tmp_path) == []

    def test_validate_inventory_includes_missing_patterns(self, tmp_path, monkeypatch):
        monkeypatch.setattr("auto_kit.pattern_runner.PATTERNS_ROOT", tmp_path)
        (tmp_path / "csv-to-crm").mkdir()
        (tmp_path / "extra" / "fixtures").mkdir(parents=True)
        assert discover_patterns() == []
        assert {p.name for p in validation_paths()} == EXPECTED_PATTERNS | {"extra"}
        for path in validation_paths():
            assert "Missing required file: workflow.json" in validate_pattern(path)

    def test_discovery_from_unrelated_directory(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        assert {p.name for p in discover_patterns()} == EXPECTED_PATTERNS
        assert discover_patterns() == validation_paths()

    @pytest.mark.parametrize(
        ("name", "file", "content"),
        [
            ("csv-to-crm", "fixtures/input.csv", None),
            ("csv-to-crm", "fixtures/input.csv", "name\nAlice\n"),
            ("csv-to-crm", "fixtures/input.csv", "name,email\nAlice\n"),
            ("email-parser", "fixtures/input.json", None),
            ("email-parser", "fixtures/input.json", "["),
            ("email-parser", "fixtures/input.json", "{}"),
            ("email-parser", "fixtures/input.json", "[null]"),
            ("calendar-booking", "fixtures/input.json", "[]"),
            ("webhook-router", "fixtures/expected_output.json", "invalid"),
            ("webhook-router", "fixtures/expected_output.json", "[]"),
            ("webhook-router", "workflow.json", '{"name":"Empty"}'),
        ],
    )
    def test_invalid_fixture_or_manifest(self, tmp_path, name, file, content):
        path = shutil.copytree(PATTERNS_ROOT / name, tmp_path / name)
        if content is None:
            (path / file).unlink()
        else:
            (path / file).write_text(content)
        assert any(file in issue for issue in validate_pattern(path))
        result = run_pattern_module(path)
        assert not result.passed
        assert any(file in error for error in result.errors)

    def test_unknown_fixture_rejected_before_import(self, tmp_path):
        path = shutil.copytree(PATTERNS_ROOT / "csv-to-crm", tmp_path / "csv-to-crm")
        (path / "python/main.py").write_text("raise AssertionError('unexpected import')")
        result = run_pattern_module(path, "alternative")
        assert not result.passed
        assert result.errors == ["Unknown fixture: alternative"]

    def test_output_comparison_requires_execution(self, tmp_path):
        path = shutil.copytree(PATTERNS_ROOT / "csv-to-crm", tmp_path / "csv-to-crm")
        (path / "fixtures/expected_output.json").write_text('{"total": 0}')
        assert validate_pattern(path) == []
        result = run_pattern_module(path)
        assert not result.passed
        assert result.errors == ["Output mismatch"]
        assert result.actual_output["total"] == 6

    def test_pattern_result_summary(self):
        r = PatternResult(pattern_name="csv", fixture_name="default", passed=True)
        assert "PASS" in r.summary()
        r2 = PatternResult(
            pattern_name="csv", fixture_name="default", passed=False, errors=["fail"]
        )
        assert "FAIL" in r2.summary()
