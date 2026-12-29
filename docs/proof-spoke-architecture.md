# Related automation projects

The [capability registry](../src/auto_kit/registry/capabilities.yaml) lists three companion projects alongside the three runnable examples. An MCP client can look up each companion and its documentation. A call to run one returns `not_runnable`.

| Project | Relationship to Automation Kit |
| :--- | :--- |
| [API Webhook Bridge](case-studies/api-webhook-bridge.md) | Pins a specific Kit commit for contract loading and mock clients. The bridge handles field mapping, duplicate delivery and audit records. |
| [Automation Debugger](case-studies/automation-debugger.md) | Runs independently. It uses synthetic failures to test diagnosis, replay decisions and repair reports. |
| [Sheets Airtable Sync](https://github.com/stefan-mcf/sheets-airtable-sync) | Runs its own spreadsheet checks. It previews Airtable upserts and reports rows that need correction. |

## Choosing an example

The [Kit webhook router](../patterns/webhook-router/) records which handler receives each event. To inspect field mapping and the effect of sending the same event twice, use the Bridge. To investigate an event that already failed, use the Debugger.

The Kit’s [registry tests](../tests/test_capability_registry.py) check that each local reference exists. Each project maintains its own examples and test results.
