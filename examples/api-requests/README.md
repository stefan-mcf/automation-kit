# Local API examples

Install the package with the [quickstart](../../docs/quickstart.md), then start the server.

```bash
python -m auto_kit.api
```

In a second terminal, start at the repository root and use curl 7.82 or later.

```bash
cd examples/api-requests
base=http://127.0.0.1:8000
api=$base/patterns
run=$api/csv-to-crm/run
curl -fsS "$run" --json \
  @csv-to-crm-request.json
```

The URL selects the pattern. Each request uses its bundled `default` fixture.
An unknown fixture returns **404**. Extra fields such as `input` return **422**.

| Request | Expected response |
| --- | --- |
| [CSV import](csv-to-crm-request.json) | [Five mock contacts](../api-responses/csv-to-crm-response.json) |
| [Webhook routing](webhook-router-request.json) | [Three routed events and two dead letters](../api-responses/webhook-router-response.json) |
