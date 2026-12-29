# MCP SDK migration

A fresh installation of Automation Kit passed the direct handler tests but failed to start the MCP server. The dependency range allowed the Python SDK to advance to version 2. The server still imported `FastMCP` through the old interface.

## Reproducing the failure

Calling a handler directly bypasses server construction. The [transport test](../tests/test_mcp_transport.py) launches a separate process and requires an SDK client to complete the initial handshake. In the failing installation the process stopped before the client could discover a single tool.

The [repair](https://github.com/stefan-mcf/automation-kit/commit/3ca13269ce33d77a8149289a626e3a8483bc8013) adopted `mcp.server.MCPServer`, updated the client response fields and limited the [dependency range](../pyproject.toml) to `mcp>=2.0.0,<3`. Keeping one supported major version lets the test exercise the same server interface that new installations use.

## Test coverage

| Check | Failure it can detect |
| :--- | :--- |
| [Handler calls](../tests/test_mcp_server.py) | A disallowed pattern executes or a companion project appears runnable. |
| [Client session](../tests/test_mcp_transport.py) | The server cannot start, register tools, find its installed files or return a usable result over standard input and output. |
| [Wheel installation](../.github/workflows/ci.yml) | The package depends on workflow files that only exist in the source checkout. |

The [client test](mcp.md#client-session) checks both the server module and the CLI entry point with synthetic inputs. Its scope is the Python SDK over stdio. Other MCP clients and network transports require separate compatibility tests.

## Engineering review

The maintainer set the scope and release constraints. Codex reproduced the startup failure, implemented the SDK change and added the regression test. A separate automated review checked the patch. The [CI history for the repair](https://github.com/stefan-mcf/automation-kit/actions?query=sha%3A3ca13269ce33d77a8149289a626e3a8483bc8013) records the checks at that revision.
