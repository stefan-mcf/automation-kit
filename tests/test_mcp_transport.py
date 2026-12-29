"""Exercise the actual MCP stdio boundary, beyond direct handler unit tests."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from auto_kit.paths import EXPECTED_PATTERNS, PACKAGE_ROOT


def payload(result):
    assert not result.is_error
    return json.loads(result.content[0].text)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "args", [["-m", "auto_kit.mcp_server"], ["-m", "auto_kit.cli", "mcp-serve"]]
)
async def test_stdio_initialization_discovery_and_bounded_execution(
    args: list[str], tmp_path: Path
) -> None:
    # A client may start the server in a project with its own patterns directory.
    decoy = tmp_path / "patterns/webhook-router"
    decoy.mkdir(parents=True)
    (decoy / "workflow.json").write_text("{}")
    server = StdioServerParameters(
        command=sys.executable,
        args=args,
        cwd=str(tmp_path),
        env={"PYTHONPATH": str(PACKAGE_ROOT.parent), "AUTO_KIT_USE_LIVE_SERVICES": "false"},
    )
    async with asyncio.timeout(30):
        async with stdio_client(server) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                initialized = await session.initialize()
                assert initialized.server_info.name == "automation-kit"
                tools = await session.list_tools()
                assert {"health", "list_patterns", "run_pattern", "run_capability"} <= {
                    tool.name for tool in tools.tools
                }

                health = payload(await session.call_tool("health", {}))
                assert health["status"] == "ok"
                assert health["fixture_safe"] is True
                assert health["live_services_used"] is False
                assert (health["patterns"], health["sectors"], health["capabilities"]) == (7, 9, 6)

                catalogue = payload(await session.call_tool("list_patterns", {}))
                assert {p["name"] for p in catalogue["patterns"]} == EXPECTED_PATTERNS
                report = payload(await session.call_tool("validate_all", {}))
                assert (report["passed"], report["failed"]) == (7, 0)

                for tool, target in (
                    ("run_pattern", {"pattern_name": "webhook-router"}),
                    ("run_capability", {"capability_id": "pattern.webhook-router.default"}),
                ):
                    allowed = payload(
                        await session.call_tool(tool, {**target, "fixture_name": "default"})
                    )
                    assert allowed["status"] == "passed"
                    assert allowed["validation_summary"] == {
                        "passed": True,
                        "fixture_name": "default",
                    }
                    assert len(allowed["output"]["routed_events"]) == 3
                    assert len(allowed["output"]["dead_letter"]) == 2
                    assert allowed["live_services_used"] is False

                    unknown = payload(
                        await session.call_tool(tool, {**target, "fixture_name": "other"})
                    )
                    assert unknown["status"] == "not_found"
                    assert unknown["errors"] == ["Unknown fixture: other"]
                    assert "output" not in unknown
                    assert unknown["live_services_used"] is False

                rejected = payload(
                    await session.call_tool(
                        "run_pattern", {"pattern_name": "product-creative-pack"}
                    )
                )
                assert rejected["status"] == "rejected"
                assert rejected["live_services_used"] is False
