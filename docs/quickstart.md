# Local setup

Use Python 3.11 or later. Run the commands at the root of the checkout you want to test. The shell examples use Bash or Zsh.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

The editable install reads the Python files and workflow data in this checkout. Setup requires access to the Python dependencies. The examples need no provider accounts or API keys.

## First run

```bash
auto-kit list-patterns
auto-kit validate-all
auto-kit run \
  patterns/csv-to-crm
auto-kit mcp-validate
```

Expect seven workflows, seven successful validations and `[PASS] csv-to-crm/default`. The registry contains **nine sectors and six capabilities**. Three capabilities can run locally and three describe companion projects.

The command line prints a summary. Inspect the [input CSV](../patterns/csv-to-crm/fixtures/input.csv) and [expected contacts](../patterns/csv-to-crm/fixtures/expected_output.json) to check which fields change. Use the [local API](api.md) to retrieve the actual result as JSON.

## Test the checkout

```bash
python -m pytest -q
python -m ruff check .
python -m mypy src
```

The tests include the [MCP client and server](mcp.md). Docker is optional for local development. The [packaging guide](deployment.md) covers a separate wheel installation and the Compose service.
