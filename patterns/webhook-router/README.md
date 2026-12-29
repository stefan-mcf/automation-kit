# Webhook routing

The router handles **three of five recorded events**. The [sample batch](fixtures/input.json) also includes an unknown event type and a record with no type. Both appear in the [dead letter list](fixtures/expected_output.json) with distinct reasons.

## Dispatch rules

The router looks up the event type and checks that the required keys exist before it calls a handler. An order with a zero amount passes this check. An order without an amount returns `missing_required_fields: amount`.

| Event | Required keys |
| :--- | :--- |
| `order.created` | `order_id`, `amount` |
| `lead.captured` | `name`, `email` |
| `ticket.created` | `ticket_id`, `priority` |

The handler returns a routing decision. Field checks do not validate the values or verify a sender signature. The workflow reads a file and never opens a webhook endpoint.

## Repeated and rejected events

Two deliveries of the same order both reach the order handler. Orders and tickets retain their supplied IDs. The lead handler builds an ID from the name, so two people named Alice both receive `lead-Alice`.

Each dead letter records the event type, an ID and the reason for rejection. The list lasts for one batch and omits the original payload. Replaying a rejected event would require the source record.

## Local checks

Run these checks in the repository root. The tests cover both rejection paths in the sample, missing fields and repeated deliveries. The [MCP client test](../../tests/test_mcp_transport.py) also runs this workflow through a server process.

```bash
pattern=patterns/webhook-router
auto-kit run "$pattern"
python -m pytest -q "$pattern"
```

[Local setup](../../docs/quickstart.md) · [Workflow](workflow.json) · [Python](python/main.py) · [Tests](python/test_webhook_router.py)
