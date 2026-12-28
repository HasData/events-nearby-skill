---
name: events-week
description: Today, this weekend and next week in a city in one list - Google's events listings for those three searches merged, without repeats, sorted by start, with venues - through HasData APIs. Each listing holds about ten events, so it's a shortlist, not a complete calendar. Use for "what's on in X over the next week or so", "plan my week in", "anything happening in X before New Year".
license: MIT
---

# events-week

Uses the engine of the `events-nearby` skill next to this one:
`../events-nearby/scripts/events.py` (in Claude Code: `${CLAUDE_SKILL_DIR}/../events-nearby/scripts/events.py`).
If that folder is missing, install the whole pack: `npx skills add hasdata/events-nearby-skill`.

1. Take the city (with its state or country when the name is shared: "Portland, OR").
2. Run `python3 "${CLAUDE_SKILL_DIR}/../events-nearby/scripts/events.py" week Chicago`. `--demo` runs the recorded city.
3. Show the list as printed. `event-details` and `event-calendar` work on it by number.

Cost: 30 credits (three Google searches); 0 again in the same clock hour.

Dates, times and venues are Google's listing. Never add an event that isn't listed.
