---
name: event-calendar
description: Events from the last list into a calendar file (.ics) that any calendar app opens - title, start, venue, Google's end time when it gives one (else two hours), all-day entries for events without a time - written locally, sent nowhere. Use for "add these to my calendar", "make a calendar file for the weekend", "export #2 and #5".
license: MIT
---

# event-calendar

Uses the engine of the `events-nearby` skill next to this one:
`../events-nearby/scripts/events.py` (in Claude Code: `${CLAUDE_SKILL_DIR}/../events-nearby/scripts/events.py`).
If that folder is missing, install the whole pack: `npx skills add hasdata/events-nearby-skill`.

1. Take the numbers the user picked from the last list (all of them when none).
2. Run `python3 "${CLAUDE_SKILL_DIR}/../events-nearby/scripts/events.py" calendar 8 13 19 --out weekend.ics`.
   `--demo` writes the recorded picks.
3. Tell the user where the file is and to open it with their calendar app. The engine adds nothing to any calendar
   itself and sends nothing.

Cost: 0 credits (no request).

Times are written as local time without a time zone, the way Google lists them; an event gets Google's end time when
it gives one ("2 – 4 PM"), else two hours; an event with no time becomes an all-day entry (several days for "Dec 26 –
28"); one without a date is left out (the output says which), and a pick with no dated event at all is an error.
