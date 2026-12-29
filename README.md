# Automation Kit

[![CI](https://github.com/stefan-mcf/automation-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/stefan-mcf/automation-kit/actions/workflows/ci.yml)

**Python workflow tests with FastAPI and the Model Context Protocol (MCP)**

Automation Kit pairs seven workflow definitions with Python implementations, sample inputs and expected results. The command line runs **all seven workflows** locally. FastAPI and the MCP server list the same seven. Clients can run **three workflows** with the supplied data, covering CRM import, lead enrichment and webhook routing.

The [CRM import](patterns/csv-to-crm/) reads **six rows and produces five mock contacts**. Rows one and five share an email address. The later row replaces the company, phone number and source. Keeping the first row would give the right count and the wrong contact details.

[Run the checks](#run-the-local-checks) · [Workflow catalogue](docs/pattern-index.md) · [MCP tools](docs/mcp.md) · [Evidence](EVIDENCE.md)

![All seven workflows run on the command line. FastAPI and MCP admit three to the same Python runner, which compares the output with the expected JSON.](docs/screenshots/execution.svg)

## Workflow execution

Each [workflow definition](patterns/csv-to-crm/workflow.json) names the steps and their connections. The [validator](src/auto_kit/workflow_schema.py) checks that each connection points to a named step. The [runner](src/auto_kit/pattern_runner.py) executes the Python implementation and compares the entire result with the saved JSON.

| Interface | Available operations |
| :--- | :--- |
| [**CLI**](src/auto_kit/cli.py) | Validate and run the three shared workflows plus calendar booking, email routing, Slack alerts and product briefs. |
| [**FastAPI**](docs/api.md) | Inspect each workflow, run one of the three permitted samples and retrieve its output as JSON. |
| [**MCP**](docs/mcp.md) | Inspect and validate workflows, look up registered capabilities and run the same three samples over standard input and output. |

The [CRM importer](patterns/csv-to-crm/python/main.py) trims and lowercases each address before matching records. A blank address skips the row without adding to the duplicate count. In the [sample CSV](patterns/csv-to-crm/fixtures/input.csv), Alice Johnson’s source changes from `website` to `email`. The [expected contacts](patterns/csv-to-crm/fixtures/expected_output.json) retain her updated company and phone number.

## MCP tool calls

The [transport test](tests/test_mcp_transport.py) starts a server in a separate process, opens a client session and discovers the tools. The client runs the webhook example by workflow name and again by capability ID. It also requests a missing sample and tries to run a workflow restricted to the command line.

| Request | Server response |
| :--- | :--- |
| **Webhook batch** | `passed`. The router handles three events and records two dead letters, one with an unknown event type and one with no type. |
| **Unknown sample** | `not_found`. Both run tools refuse the request without returning the default result. |
| **Product brief** | `rejected`. The server lists the workflow but refuses to run it. |

The test starts the server in a directory containing an incomplete webhook definition. The call succeeds only if the server finds the [installed workflow](src/auto_kit/paths.py) instead of loading the file in the client’s directory.

## Run the local checks

Use Python 3.11 or later in the repository root. The examples use synthetic data and mock services. No provider credentials are required.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
auto-kit validate-all
auto-kit run \
  patterns/csv-to-crm
auto-kit mcp-validate
```

![Terminal output shows seven valid workflows, a passing CSV import and a registry with nine sectors and six capabilities.](docs/screenshots/cli.png)

`validate-all` checks files, workflow connections and data formats. Run `python -m pytest -q` to compare [all seven outputs](tests/test_all_patterns.py) and exercise the HTTP and MCP clients.

The [CI workflow](.github/workflows/ci.yml) installs the wheel outside the checkout. It also starts the packaged API in Docker, checks which workflows can run and verifies the five contacts returned by the CSV import.

## Documentation and reuse

| Guide | Contents |
| :--- | :--- |
| [Architecture](docs/architecture.md) | Workflow schema, Python execution and package layout |
| [MCP compatibility](docs/engineering-workflow.md) | The SDK change that broke server startup while handler tests still passed |
| [Local deployment](docs/deployment.md) | Wheel installation, Docker Compose and API checks |
| [Related projects](docs/proof-spoke-architecture.md) | The version pinned by API Webhook Bridge and the independent Automation Debugger |

[Local setup](docs/quickstart.md) · [API requests and responses](examples/api-requests/) · [MCP client example](examples/mcp/) · [MIT licence](LICENSE)
