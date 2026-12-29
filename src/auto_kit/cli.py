"""List, validate and run automation patterns."""

from __future__ import annotations

from pathlib import Path

import typer

from auto_kit.capability_registry import CapabilityRegistry
from auto_kit.mcp_server import main as run_mcp_server
from auto_kit.paths import EXPECTED_PATTERNS, PATTERNS_ROOT
from auto_kit.pattern_runner import (
    discover_patterns,
    load_workflow_json,
    run_pattern_module,
    validate_pattern,
    validation_paths,
)

app = typer.Typer(name="auto-kit", help="Low-code automation pattern library.")


def _pattern_path(value: str) -> Path:
    """Resolve documented patterns/<name> arguments against the installed catalogue."""
    path = Path(value)
    if path.parent == Path("patterns") and path.name in EXPECTED_PATTERNS:
        return PATTERNS_ROOT / path.name
    return path


@app.command()
def list_patterns() -> None:
    """List all available patterns."""
    patterns = discover_patterns()
    if not patterns:
        typer.echo("No patterns found.")
        return

    typer.echo(f"Found {len(patterns)} pattern(s):\n")
    for p in patterns:
        try:
            wf = load_workflow_json(p)
            desc = wf.description or "(no description)"
            typer.echo(f"  {p.name:<25} {desc}")
        except Exception:
            typer.echo(f"  {p.name:<25} (invalid workflow.json)")

    undiscovered = sorted(set(validation_paths()) - set(patterns))
    if undiscovered:
        typer.echo(f"\n{len(undiscovered)} pattern(s) missing workflow.json:")
        for path in undiscovered:
            typer.echo(f"  {path.name}")


@app.command()
def validate(pattern_path: str) -> None:
    """Validate a specific pattern directory."""
    issues = validate_pattern(_pattern_path(pattern_path))
    if not issues:
        typer.echo(f"[PASS] {pattern_path}")
    else:
        typer.echo(f"[FAIL] {pattern_path}")
        for issue in issues:
            typer.echo(f"  - {issue}")
        raise typer.Exit(code=1)


@app.command()
def run(pattern_path: str) -> None:
    """Run a pattern's Python equivalent and compare with expected output."""
    result = run_pattern_module(_pattern_path(pattern_path))
    typer.echo(result.summary())
    if not result.passed:
        if result.errors:
            for err in result.errors:
                typer.echo(f"  Error: {err}")
        raise typer.Exit(code=1)


@app.command(name="validate-all")
def validate_all() -> None:
    """Validate the complete catalogue, including any missing patterns."""
    patterns = validation_paths()
    if not patterns:
        typer.echo("No patterns found.")
        raise typer.Exit(code=1)

    passed = 0
    failed = 0
    for p in patterns:
        typer.echo(f"  Checking {p.name}... ", nl=False)
        issues = validate_pattern(str(p))
        if not issues:
            typer.echo("PASS")
            passed += 1
        else:
            typer.echo("FAIL")
            for issue in issues:
                typer.echo(f"    - {issue}")
            failed += 1

    typer.echo(f"\n{passed + failed} pattern(s): {passed} passed, {failed} failed")
    if failed > 0:
        raise typer.Exit(code=1)


@app.command(name="mcp-validate")
def mcp_validate() -> None:
    """Validate the MCP sector/capability registry."""
    registry = CapabilityRegistry.load_default()
    sector_count = len(registry.list_sectors())
    capability_count = len(registry.list_capabilities())
    typer.echo(
        f"MCP registry valid: {sector_count} sectors, {capability_count} capabilities"
    )


@app.command(name="mcp-serve")
def mcp_serve() -> None:
    """Run the Automation Kit MCP server over stdio."""
    run_mcp_server()


if __name__ == "__main__":
    app()
