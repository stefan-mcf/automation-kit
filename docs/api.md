# Local HTTP API

[FastAPI](../src/auto_kit/api.py) lists seven workflows. Requests can run the CRM import, lead enrichment and webhook routing on their bundled samples. The server accepts no uploaded contacts or custom event payloads.

After [installation](quickstart.md), start the local server.

```bash
python -m auto_kit.api
```

Uvicorn listens on `127.0.0.1:8000`. Open `/docs` for the interactive client or `/openapi.json` for the request and response schemas.

## Inspect and run a workflow

In a second terminal, use curl 7.82 or later. This example reads the catalogue and runs the [CSV import](../patterns/csv-to-crm/).

```bash
base=http://127.0.0.1:8000
api=$base/patterns
curl -fsS "$api"
curl -fsS --json '{}' \
  "$api/csv-to-crm/run"
```

The request body is optional. An empty object selects `default`, as does the [explicit fixture name](../examples/api-requests/csv-to-crm-request.json). The [CSV response](../examples/api-responses/csv-to-crm-response.json) contains five mock contacts and one duplicate across six rows. Check `status` and `validation_summary.passed` after HTTP 200. A comparison failure still returns the output and the list of errors.

| Method | Endpoint and result |
| :--- | :--- |
| **GET** | `/health` reports process status and flags for sample data and live service use. |
| **GET** | `/patterns` lists workflows and shows which have `api_run_enabled` set. |
| **GET** | `/patterns/{name}` returns the description, node and connection counts, metadata and execution permission. |
| **POST** | `/patterns/{name}/run` returns the output, comparison result, warnings and errors. |

## Requests the server refuses

| HTTP | Reason |
| :--- | :--- |
| **400** | The workflow exists but only the CLI can run it. |
| **404** | A valid name refers to an unknown workflow or fixture. |
| **413** | The streamed body exceeds 64 KiB. |
| **422** | The name is invalid, the body is malformed or the object contains an unsupported field such as `input`. |

The [API tests](../tests/test_api.py) compare the saved [requests and responses](../examples/api-requests/) with actual runs, check the OpenAPI request schema and exercise the size limit.

## Local integration policy

The [Executor policy](../executor.policy.yaml) describes the local OpenAPI service. It allows reads by default, requires operator approval for writes and expects at least seven patterns. [Policy tests](../tests/test_executor_adoption.py) check the configuration. The API has no built-in authentication or operator approval screen. Keep it on the loopback interface.
