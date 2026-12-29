# Workflow catalogue

All seven examples use synthetic inputs. The links in the first column open the implementation guides. The second column links to each complete expected result.

## Command line, FastAPI and MCP

| Workflow | Sample result |
| :--- | :--- |
| [CRM import](../patterns/csv-to-crm/) | [Five contacts](../patterns/csv-to-crm/fixtures/expected_output.json) remain after two rows match on email. The last row for that address supplies the contact details. |
| [Lead enrichment](../patterns/lead-enrichment/) | [Three matches](../patterns/lead-enrichment/fixtures/expected_output.json) return company details. The fourth domain needs research. |
| [Webhook routing](../patterns/webhook-router/) | [Three events](../patterns/webhook-router/fixtures/expected_output.json) reach handlers. Two go to the dead letter list because the event type is unknown or absent. |

The router checks required fields. It does not verify sender signatures. The dead letter list records reasons for the current batch and omits the full payload a replay would need.

## Command line only

| Workflow | Sample result |
| :--- | :--- |
| [Calendar booking](../patterns/calendar-booking/) | A meeting overlaps the requested slot. The calendar returns [three alternatives](../patterns/calendar-booking/fixtures/expected_output.json) and creates no event. |
| [Email routing](../patterns/email-parser/) | Keyword scores assign [four messages](../patterns/email-parser/fixtures/expected_output.json) to queues. A fifth goes to a person for review. |
| [Product creative](../patterns/product-creative-pack/) | A product brief yields [three prompts and mock asset records](../patterns/product-creative-pack/fixtures/expected_output.json) for approval. The workflow generates no images. |
| [Slack alerts](../patterns/slack-alerts/) | [Four mock alerts](../patterns/slack-alerts/fixtures/expected_output.json) remain after the second low inventory warning is suppressed. |

The calendar example sends no confirmation email. The email score counts keyword matches without calling a model. Slack suppression uses event type and severity within one batch, so two distinct incidents with the same pair can collapse into one alert.

## Verification

[Catalogue tests](../tests/test_all_patterns.py) compare the discovered names with the expected set, check the files for each workflow and run every Python implementation against its saved result. [Interface tests](../tests/test_api.py) check which workflows the API permits.

[Local setup](quickstart.md) · [Execution model](architecture.md) · [MCP examples](../examples/mcp/)
