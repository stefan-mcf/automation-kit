# Workflow diagram and terminal capture

[Workflow execution](execution.svg) shows the seven patterns that the [CLI](../../src/auto_kit/cli.py) can run and the three that [FastAPI](../../src/auto_kit/api.py) and [MCP](../../src/auto_kit/mcp_server.py) allow. All three interfaces use the same [Python runner](../../src/auto_kit/pattern_runner.py).

[Terminal capture](cli.png) records the local checks below. After [installation](../quickstart.md), run them in order.

```bash
auto-kit validate-all
auto-kit run \
  patterns/csv-to-crm
auto-kit mcp-validate
```

The capture covers workflow validation, one CSV execution and the registry. The [verification guide](../../EVIDENCE.md) links the full output comparisons and the client tests.
