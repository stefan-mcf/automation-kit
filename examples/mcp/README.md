# Local MCP session

After [installation](../../docs/quickstart.md), run `auto-kit mcp-validate`.
The registry should contain **nine sectors** and **six capabilities**.

Configure an MCP client to launch the installed command over standard input and output.
Use the absolute path to `auto-kit` if the client starts outside your virtual environment.

```json
{
  "mcpServers": {
    "automation-kit": {
      "command": "auto-kit",
      "args": ["mcp-serve"]
    }
  }
}
```

Call `run_capability` with these arguments.

```json
{
  "capability_id":
    "pattern.webhook-router.default"
}
```

The server selects the default sample and reports `passed`, with three routed events and two dead letters.
Repeat the call with `fixture_name` set to `other`. The response should report
`not_found` and contain no workflow output.

The [stdio test](../../tests/test_mcp_transport.py) runs these checks with a real MCP client.
