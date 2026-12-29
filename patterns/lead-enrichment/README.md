# Lead enrichment

The [four sample leads](fixtures/input.json) include three companies in a local lookup table. The fourth, Unknown Corp, stays in the result with its original contact details and a **needs research** status.

## Domain matching

The [lookup](../../src/auto_kit/mock_clients.py) trims whitespace and lowercases the domain before looking for an exact match. It does not infer a parent domain or search by company name. For example, `acmecorp.com` matches the sample record but `sales.acmecorp.com` needs research.

| Company | Domain and result |
| :--- | :--- |
| **Acme Corp** | `acmecorp.com` matches manufacturing in North America. |
| **Globex Inc.** | `globex.io` matches software in Europe. |
| **Initech** | `initech.org` matches technology in North America. |
| **Unknown Corp** | No match for `unknowncorp.xyz`. Keep the lead for research. |

## Returned records

A match supplies the company name, industry, size, region, contact role and a sample source URL. The URL is a fixture value. The lookup makes no web requests.

For each unmatched domain, the company name stays intact and the additional fields remain `null`. The [saved result](fixtures/expected_output.json) preserves the input order, contact names and email addresses. A consumer can filter on `enrichment_status` without joining the results back to the original leads.

The workflow stops at the returned records. It makes no CRM updates.

## Local checks

Run the sample and domain tests in the repository root. The expected totals are **three enriched** and **one for research**. FastAPI and MCP expose the same sample.

```bash
name=lead-enrichment
p=patterns/$name
auto-kit run "$p"
python -m pytest -q "$p"
```

[Local setup](../../docs/quickstart.md) · [Workflow](workflow.json) · [Python](python/main.py) · [Tests](python/test_lead_enrichment.py)
