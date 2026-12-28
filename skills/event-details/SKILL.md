---
name: event-details
description: One event from the last events list - its description as the listing gives it, the venue's address and its Google rating, the event page, and the ticket sellers Google lists with the ones Google marks official - through HasData APIs. Use for "tell me more about #3", "where do I buy tickets for", "what time does X start", "is that ticket site official".
license: MIT
---

# event-details

Uses the engine of the `events-nearby` skill next to this one:
`../events-nearby/scripts/events.py` (in Claude Code: `${CLAUDE_SKILL_DIR}/../events-nearby/scripts/events.py`).
If that folder is missing, install the whole pack: `npx skills add hasdata/events-nearby-skill`.

1. Take the event's number in the last list (from `events-nearby` or `events-week`), or words of its title.
2. Run `python3 "${CLAUDE_SKILL_DIR}/../events-nearby/scripts/events.py" details 8`. `--demo` runs the recorded event.
3. Show it as printed. Say which ticket sellers Google marks official and which it doesn't, counting the ones listed
   behind Google redirect links; never call a seller official or a reseller on your own. Nothing is bought.

Cost: 10 credits; 0 again the same day. An event's token from Google expires within minutes: when it has, the engine
runs the event's own search once more (10 credits), finds the same event by its id, and keeps the fresh tokens for the
rest of the list.

Times can differ between the listing and the seller's page when an event has several shows: say so, and point to the
seller's page.
