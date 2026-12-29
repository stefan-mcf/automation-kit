# Email routing

The [sample inbox](fixtures/input.json) contains five messages. Four receive queue labels for support, sales, billing and spam. The greeting “Hey there” has no matching keywords, so the fifth message needs **human review**.

## Scoring rules

The [classifier](python/main.py) joins the subject and body, lowercases the text and checks for each listed phrase. A spam match takes priority over every other category. Otherwise, the highest keyword count wins. Ties favour support, then sales, then billing.

| Matches in the winning category | Routing decision |
| :--- | :--- |
| **None** | Unknown intent, score 0. Human review. |
| **One** | Score 0.35. Keep the suggested intent for review. |
| **Two** | Score 0.70. Assign the matching queue. |
| **Three or more** | Cap the score at 1.00. Assign the queue. |

The threshold for automatic routing is 0.60 outside the spam rule. The [result](fixtures/expected_output.json) calls the score `confidence`. It measures keyword matches without estimating a probability or calling a model.

Repeated uses of one keyword count once. Overlapping terms can count separately. For example, “plans” matches both `plan` and `plans`, enough to clear the sales threshold on its own.

## Local checks

Run the sample and rule tests in the repository root. The tests check the threshold and spam priority. This command line workflow assigns labels locally without connecting to a mailbox.

```bash
pattern=patterns/email-parser
auto-kit run "$pattern"
python -m pytest -q "$pattern"
```

[Local setup](../../docs/quickstart.md) · [Workflow](workflow.json) · [Python](python/main.py) · [Tests](python/test_email_parser.py)
