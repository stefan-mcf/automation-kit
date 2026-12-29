# Workflow execution

Automation Kit keeps a description of each workflow beside the Python code that runs it. In the [CRM import](../patterns/csv-to-crm/), the [graph](../patterns/csv-to-crm/workflow.json) identifies the steps. The [Python implementation](../patterns/csv-to-crm/python/main.py) defines precisely how to match email addresses and which record to keep.

![CLI, FastAPI and MCP share a Python runner. The CLI runs all seven workflows and the other two interfaces run three.](screenshots/execution.svg)

## Files and validation

| File | Role |
| :--- | :--- |
| `workflow.json` | Names the nodes, their parameters and their connections. |
| `fixtures/` | Holds the sample CSV or JSON input and the expected JSON output. |
| `python/main.py` | Defines the `run` function that reads the sample and returns a dictionary. |
| `python/test_*.py` | Tests decisions and failure cases specific to the workflow. |
| `README.md` | Describes the example, its limits and how to reproduce it. |

The [schema](../src/auto_kit/workflow_schema.py) requires unique node names and checks both ends of every connection. The workflow files use Automation Kit’s own format. Running these steps in n8n, Make or Zapier requires a separate implementation.

The [validator](../src/auto_kit/pattern_runner.py) checks the expected inventory as well as the directories it finds. A missing definition fails validation even if that workflow disappears from the discovery list. Before execution, the validator checks the CSV header and row widths or the JSON input shape.

## Output comparison

The runner loads the named Python module, calls `run` with the pattern directory and compares the entire returned dictionary with the expected output. Only run code from trusted directories. The CLI can load a custom Python implementation when given an explicit path.

For example, a CRM import can return the correct count while keeping an old phone number. The [comparison tests](../tests/test_pattern_runner.py) distinguish a valid set of files from a matching result. The [catalogue test](../tests/test_all_patterns.py) runs all seven comparisons.

## Package layout

[Resource paths](../src/auto_kit/paths.py) locate the workflow files beside the source tree for editable installs and inside the Python package for wheels. The [package configuration](../pyproject.toml) includes the workflow files, registry and guides referenced by the registry. The [Docker image](../Dockerfile) installs the wheel and runs as an unprivileged user.

The [HTTP API](api.md) and [MCP server](mcp.md) share a list of three permitted workflows. They accept only the default sample. [Mock clients](../src/auto_kit/mock_clients.py) store CRM contacts, look up leads and record Slack alerts. The [calendar workflow](../patterns/calendar-booking/python/main.py) checks recorded events directly.

The [creative workflow](../patterns/product-creative-pack/) prepares prompts and mock asset records for approval. It never submits an image job. The separate [ComfyUI client](../src/auto_kit/comfyui_client.py) requires explicit enablement and an endpoint. Its [tests](../tests/test_comfyui_client.py) replace network calls locally.
