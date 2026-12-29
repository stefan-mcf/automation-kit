# Model Context Protocol

The [MCP server](../src/auto_kit/mcp_server.py) communicates with a local client over standard input and output. A client can inspect every workflow, then check which ones it can run before making a tool call.

After [installation](quickstart.md), run `auto-kit mcp-validate` to check the packaged registry. Configure the client to launch `auto-kit mcp-serve` as a subprocess. The [client example](../examples/mcp/) includes the command and arguments.

## Client session

Run the [transport test](../tests/test_mcp_transport.py) to exercise the Python SDK client and server together.

```bash
python -m pytest -q \
  tests/test_mcp_transport.py
```

The test starts each server entry point in a temporary working directory. It puts an incomplete webhook definition there so a server that searches the client’s directory will fail. The client initialises a session, lists tools, reads the catalogue and checks all seven workflows.

| Call | Expected behaviour |
| :--- | :--- |
| **Run a pattern** | `run_pattern` with `webhook-router` returns three routed events and two dead letters. |
| **Run by ID** | `run_capability` with the [webhook ID](../examples/mcp/) returns the same counts. |
| **Change the sample** | Both tools return `not_found` for the fixture `other`. Neither returns workflow output. |
| **Request creative work** | `run_pattern` returns `rejected` for `product-creative-pack`. |

A refusal arrives as an application result within a successful protocol exchange. Read the returned `status` before using any output. The [handler tests](../tests/test_mcp_server.py) also cover companion projects, which return `not_runnable`.

## Discovery and execution

The [six capabilities](../src/auto_kit/registry/capabilities.yaml) are a separate index from the seven workflows. Three entries run local patterns and three point to [related projects](proof-spoke-architecture.md). The [nine sectors](../src/auto_kit/registry/sectors.yaml) group entries by purpose. A sector can have no registered capabilities.

| Purpose | Tools |
| :--- | :--- |
| **Inspect** | `health`, `list_patterns`, `get_pattern` |
| **Check files** | `validate_pattern`, `validate_all` |
| **Find a capability** | `list_sectors`, `list_capabilities`, `get_capability` |
| **Check registration** | `validate_capability`, `get_evidence_index` |
| **Run** | `run_pattern`, `run_capability` |

Use `api_run_enabled_only=true` with `list_patterns` or `runnable_only=true` with `list_capabilities` to select the three runnable entries. The [registry loader](../src/auto_kit/capability_registry.py) checks that each named local workflow has a manifest and that each evidence path points to a packaged file.

[MCP SDK migration](engineering-workflow.md) · [HTTP API](api.md) · [Verification](../EVIDENCE.md)
