# Automation Debugger

[Automation Debugger](https://github.com/stefan-mcf/automation-debugger) investigates failed automation events. It normalises example exports, classifies the failure and decides whether the event can run again locally.

| Example | Decision |
| :--- | :--- |
| **Malformed date** | Correct the date in the sample and inspect a local replay. |
| **Duplicate event** | Refuse replay to avoid repeating an action. |
| **Missing field** | Report the missing value for correction before another attempt. |

The [Debugger package](https://github.com/stefan-mcf/automation-debugger/blob/9774e37ee0e1a27fb448428e4bd2986cb3249966/pyproject.toml) runs independently of Automation Kit. Both projects use synthetic examples and expected outcomes. The Debugger supplies its own replay rules and generates JSON, Markdown and HTML repair reports.

The [Kit router](../../patterns/webhook-router/) records reasons for routing failures. Its dead letters omit the full event body, so they cannot by themselves supply a replay request.

[Companion projects](../proof-spoke-architecture.md)
