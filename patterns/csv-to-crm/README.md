# CRM contact import

The [sample CSV](fixtures/input.csv) contains six lead records. Rows one and five share Alice Johnson’s email address. The importer keeps **five contacts** and uses the later row for Alice’s details.

## Which row survives

The [importer](python/main.py) trims whitespace and lowercases each address before matching records. A repeat replaces the entire earlier row. File order decides which fields survive, even if the replacement contains an empty field.

| Field | Row 1 | Row 5 |
| :--- | :--- | :--- |
| **Company** | Acme Corp | Acme Corp Updated |
| **Phone** | +1-555-0101 | +1-555-0105 |
| **Source** | website | email |

Both rows would give the same contact count. The [expected contacts](fixtures/expected_output.json) also pin the updated fields, so keeping row one fails the comparison.

## Counting skipped rows

`total` counts every data row. A blank address skips the row. Only a repeated, non-blank address increases `deduped_count`. Subtract the duplicate count and the number of returned contacts from the total to count blank addresses.

The [mock CRM](../../src/auto_kit/mock_clients.py) stores contacts in memory for the run. Each record has a repeatable ID based on its email address. A fresh run starts with an empty store.

## Local checks

Run these commands at the repository root after installation. The first check compares the full result with the saved JSON. The tests also cover blank addresses, mixed case and updates to an existing contact. FastAPI and MCP can run the same sample.

```bash
pattern=patterns/csv-to-crm
auto-kit run "$pattern"
python -m pytest -q "$pattern"
```

[Local setup](../../docs/quickstart.md) · [Workflow](workflow.json) · [Python](python/main.py) · [Tests](python/test_csv_to_crm.py)
