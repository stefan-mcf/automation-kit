"""Discovery, layout and fixture checks for all shipped patterns."""

from __future__ import annotations

from auto_kit.paths import PATTERNS_ROOT
from auto_kit.pattern_runner import discover_patterns, run_pattern_module, validate_pattern

EXPECTED_PATTERNS = {
    "calendar-booking",
    "csv-to-crm",
    "email-parser",
    "lead-enrichment",
    "product-creative-pack",
    "slack-alerts",
    "webhook-router",
}


class TestAllPatterns:
    """Automatically discover and test every pattern in the repository."""

    def test_exactly_seven_patterns_are_discovered(self) -> None:
        patterns = discover_patterns()
        names = {p.name for p in patterns}

        assert names == EXPECTED_PATTERNS
        assert len(patterns) == 7

    def test_each_pattern_validates_without_issues(self) -> None:
        for pattern_path in discover_patterns():
            issues = validate_pattern(str(pattern_path))

            assert not issues, f"{pattern_path.name} has issues: {issues}"

    def test_each_pattern_has_required_artifact_set(self) -> None:
        for pattern_path in discover_patterns():
            assert (pattern_path / "workflow.json").is_file(), (
                f"{pattern_path.name} missing workflow.json"
            )
            assert (pattern_path / "README.md").is_file(), f"{pattern_path.name} missing README.md"
            assert (pattern_path / "fixtures").is_dir(), f"{pattern_path.name} missing fixtures/"
            assert (pattern_path / "python" / "main.py").is_file(), (
                f"{pattern_path.name} missing python/main.py"
            )
            assert list((pattern_path / "python").glob("test_*.py")), (
                f"{pattern_path.name} missing python/test_*.py"
            )

    def test_each_pattern_has_input_and_expected_fixtures(self) -> None:
        for pattern_path in discover_patterns():
            fixtures_dir = pattern_path / "fixtures"
            expected_output = fixtures_dir / "expected_output.json"
            input_file = "input.csv" if pattern_path.name == "csv-to-crm" else "input.json"

            assert expected_output.is_file(), f"{pattern_path.name} missing expected_output.json"
            assert (fixtures_dir / input_file).is_file(), f"{pattern_path} missing {input_file}"

    def test_all_default_fixtures_match(self) -> None:
        for pattern_path in discover_patterns():
            result = run_pattern_module(pattern_path)
            assert result.passed, f"{result.summary()}: {result.errors}"

    def test_each_pattern_readme_is_substantial(self) -> None:
        for pattern_path in discover_patterns():
            readme = (pattern_path / "README.md").read_text()

            assert len(readme) > 50, f"{pattern_path.name} README too short ({len(readme)} chars)"

    def test_pattern_directories_match_discovered_patterns(self) -> None:
        directory_names = {path.name for path in PATTERNS_ROOT.iterdir() if path.is_dir()}
        discovered_names = {path.name for path in discover_patterns()}

        assert directory_names == discovered_names == EXPECTED_PATTERNS
