# Calendar availability

The [sample request](fixtures/input.json) asks for 14:00 to 15:00 in New York. An existing meeting fills that hour. The [result](fixtures/expected_output.json) names the meeting, sets `available` to `false` and returns **three alternatives**.

## Conflict checks

The request uses the named time zone `America/New_York`. Each recorded meeting includes a UTC offset. On the sample date, 14:00 in New York and 18:00 UTC describe the same instant.

Two appointments overlap if each starts before the other ends. The strict comparison permits back-to-back meetings. The 13:00 suggestion begins exactly when the lunch break ends.

| Candidate | New York time |
| :--- | :--- |
| **After the meeting** | 15:00 to 16:00 |
| **Before the meeting** | 13:00 to 14:00 |
| **Next day** | 14:00 to 15:00 |

The [scheduler](python/main.py) uses the first conflicting meeting to propose slots of the requested duration. It checks every candidate against all recorded meetings and drops any further clashes. A crowded calendar can leave fewer than three options.

When the requested time is free, the workflow returns a proposed event with the attendee and start and end times. It leaves the calendar untouched and sends no confirmation email.

## Local checks

Run the command line example and tests in the repository root. The tests cover time zone differences, overlapping slots and free appointments. FastAPI and MCP list this workflow for inspection only.

```bash
pattern=patterns/calendar-booking
auto-kit run "$pattern"
python -m pytest -q "$pattern"
```

[Local setup](../../docs/quickstart.md) · [Workflow](workflow.json) · [Python](python/main.py) · [Tests](python/test_calendar_booking.py)
