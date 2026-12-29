# Slack alert routing

The [sample batch](fixtures/input.json) contains five monitoring events. Two low inventory warnings describe the same item. The workflow records **four mock alerts** and lists the second warning under `suppressed`.

## Channel selection

The [formatter](python/main.py) converts the event type to a readable label and prefixes the message with its severity. Critical events use the priority channel. Other severities default to the general channel.

| Channel | Alerts in this batch |
| :--- | :--- |
| **priority** | Failed payment and urgent support ticket |
| **general** | Low inventory and successful deployment |

The [mock Slack client](../../src/auto_kit/mock_clients.py) records each message in memory. The [saved result](fixtures/expected_output.json) includes the text, channel and severity. No Slack workspace receives a message.

## Suppression across incidents

The first event for each pair of `event_type` and `severity` wins. The key excludes the affected item, so a warning for Widget A can suppress a separate warning for Widget B in the same batch.

A change in severity creates a new pair. A critical warning about the same item can still reach the priority channel. Each new batch starts with an empty set of pairs.

## Local checks

Run the command line sample and tests in the repository root. The tests exercise distinct items sharing one key and the next batch accepting a previously suppressed alert.

```bash
pattern=patterns/slack-alerts
auto-kit run "$pattern"
python -m pytest -q "$pattern"
```

[Local setup](../../docs/quickstart.md) · [Workflow](workflow.json) · [Python](python/main.py) · [Tests](python/test_slack_alerts.py)
