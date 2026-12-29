# API Webhook Bridge

[API Webhook Bridge](https://github.com/stefan-mcf/api-webhook-bridge) accepts synthetic webhook events through FastAPI. It validates source fields, maps them into destination records and records the outcome of each delivery attempt.

| Example | Result to inspect |
| :--- | :--- |
| **Contact** | The mapped fields for an Airtable upsert. |
| **Order** | The operations alert and the corresponding record changes. |
| **Payment** | The audit entry and the response to a repeated delivery. |

The [Bridge dependency declaration](https://github.com/stefan-mcf/api-webhook-bridge/blob/b6490353ab046fafa06cb7bf7af5ccfc201085ac/pyproject.toml#L12) pins Automation Kit to [commit b4b1df2](https://github.com/stefan-mcf/automation-kit/commit/b4b1df2730bc928b8c9ee96f716b706b41856cf1). It uses that revision for contract loading and mock clients. Changes on the Kit’s main branch reach this installation only when the dependency is updated.

The [Kit router](../../patterns/webhook-router/) tests handler selection. The Bridge owns the mappings, duplicate handling and audit records. The sample payment event represents a notification about a payment. Running it moves no money.

[Companion projects](../proof-spoke-architecture.md)
