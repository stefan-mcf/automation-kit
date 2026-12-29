# Verification guide

[GitHub Actions](https://github.com/stefan-mcf/automation-kit/actions/workflows/ci.yml) records the checks for each tested revision. The [workflow](.github/workflows/ci.yml) runs Python tests, Ruff and mypy before installing the wheel and starting the API in Docker.

## Workflow behaviour

| Check | Evidence |
| :--- | :--- |
| **CRM import** | The [six input rows](patterns/csv-to-crm/fixtures/input.csv) produce [five contacts](patterns/csv-to-crm/fixtures/expected_output.json). [Regression tests](patterns/csv-to-crm/python/test_csv_to_crm.py) cover blanks and repeated addresses with different capitalisation. |
| **Workflow files** | [Schema tests](tests/test_workflow_schema.py) exercise missing connection endpoints. [Runner tests](tests/test_pattern_runner.py) cover incomplete files and incorrect output. |
| **All seven results** | [Catalogue tests](tests/test_all_patterns.py) compare complete dictionaries against the [expected results](docs/pattern-index.md). |
| **HTTP requests** | [API tests](tests/test_api.py) check the published [request and response examples](examples/api-requests/), OpenAPI schema, request size and refusal codes. |
| **MCP session** | The [stdio test](tests/test_mcp_transport.py) starts the server, runs a webhook batch twice through different tools and verifies refusal of an unknown sample and a restricted workflow. |
| **Registry** | [Registry tests](tests/test_capability_registry.py) check local implementations and evidence paths. [Handler tests](tests/test_mcp_server.py) check which capabilities a client can run. |

## Reproduce the checks

After [setup](docs/quickstart.md), run these commands in the repository root.

```bash
auto-kit validate-all
auto-kit run \
  patterns/csv-to-crm
auto-kit mcp-validate
python -m pytest -q
python -m ruff check .
python -m mypy src
```

The [terminal capture](docs/screenshots/cli.png) records the first three commands. The [wheel and Docker guide](docs/deployment.md) covers installation outside the checkout and a request to the running API.

These checks use synthetic data. The CRM response records a mock upsert. The webhook result records a local routing decision. Neither confirms delivery to an external account.
