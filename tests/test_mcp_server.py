from __future__ import annotations

from pathlib import Path

import pytest

from auto_kit import mcp_server, pattern_runner
from auto_kit.paths import RESOURCE_ROOT


@pytest.mark.asyncio
async def test_mcp_list_patterns_returns_fixture_safe_metadata() -> None:
    result = await mcp_server.list_patterns()

    assert result["fixture_safe"] is True
    assert result["live_services_used"] is False
    assert "webhook-router" in {pattern["name"] for pattern in result["patterns"]}


@pytest.mark.asyncio
async def test_mcp_run_pattern_routes_to_existing_runner() -> None:
    result = await mcp_server.run_pattern(pattern_name="webhook-router", fixture_name="default")

    assert result["pattern_name"] == "webhook-router"
    assert result["status"] == "passed"
    assert result["fixture_safe"] is True
    assert result["live_services_used"] is False


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "pattern", ["product-creative-pack", "slack-alerts", "calendar-booking", "email-parser"]
)
async def test_mcp_run_pattern_rejects_non_enabled_pattern(pattern: str) -> None:
    result = await mcp_server.run_pattern(
        pattern_name=pattern,
        fixture_name="default",
    )

    assert result["status"] == "rejected"
    assert "not enabled" in result["errors"][0]
    assert result["live_services_used"] is False


@pytest.mark.asyncio
async def test_mcp_list_capabilities_can_filter_by_sector() -> None:
    result = await mcp_server.list_capabilities(sector_id="api-webhook", runnable_only=False)

    assert result["fixture_safe"] is True
    assert result["capabilities"]
    assert {capability["sector_id"] for capability in result["capabilities"]} == {"api-webhook"}


@pytest.mark.asyncio
async def test_mcp_run_capability_runs_pattern_capability() -> None:
    result = await mcp_server.run_capability(
        capability_id="pattern.webhook-router.default",
        fixture_name="default",
    )

    assert result["capability_id"] == "pattern.webhook-router.default"
    assert result["status"] == "passed"
    assert result["pattern_name"] == "webhook-router"


@pytest.mark.asyncio
async def test_mcp_run_capability_reports_companion_without_execution() -> None:
    result = await mcp_server.run_capability(
        capability_id="spoke.api-webhook-bridge.shopify-order-to-airtable-slack",
        fixture_name="default",
    )

    assert result["status"] == "not_runnable"
    assert result["fixture_safe"] is True
    assert result["live_services_used"] is False


@pytest.mark.asyncio
async def test_mcp_rejects_unknown_fixture_before_execution(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unexpected_execution(*args, **kwargs):
        pytest.fail("The runner must not be called for an unknown fixture")

    monkeypatch.setattr(mcp_server, "run_pattern_module", unexpected_execution)
    for result in (
        await mcp_server.run_pattern("csv-to-crm", "other"),
        await mcp_server.run_capability("pattern.csv-to-crm.default", "other"),
    ):
        assert result["status"] == "not_found"
        assert result["errors"] == ["Unknown fixture: other"]


@pytest.mark.asyncio
async def test_mcp_validate_all_reports_missing_patterns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(pattern_runner, "PATTERNS_ROOT", tmp_path)
    report = await mcp_server.validate_all()
    assert (report["passed"], report["failed"]) == (0, 7)


@pytest.mark.asyncio
async def test_each_evidence_entry_resolves_to_a_file() -> None:
    result = await mcp_server.get_evidence_index()
    assert len({entry["capability_id"] for entry in result["evidence"]}) == 6
    for entry in result["evidence"]:
        assert (RESOURCE_ROOT / entry["path"]).is_file()
        assert entry["status"] == "current"
