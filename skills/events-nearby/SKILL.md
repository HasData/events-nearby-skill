---
name: events-nearby
description: What's on in a city, from Google's own events listings - the events Google shows for today, tomorrow, the weekend, this week, next week or the month, each with its date, time and venue, sorted by start - through HasData APIs. Use for "what's on this weekend in", "events in Chicago tonight", "things to do in X on Saturday", "concerts in Y this week", "plan my weekend". Also holds the engine that events-week, event-details and event-calendar use.
license: MIT
compatibility: Python 3.9+ with the standard library only. Needs network access to api.hasdata.com and a HasData API key in HASDATA_API_KEY for live data. Runs on recorded data with --demo, without a key.
metadata:
  author: HasData
  version: "0.1.0"
---

# Events Nearby

The events Google lists for a city and a time, with dates and venues, ready to pick from.

## Run it

The engine is `scripts/events.py` in this folder (in Claude Code: `${CLAUDE_SKILL_DIR}/scripts/events.py`).
Use `python3` (on Windows, `python`).

1. Take the city, with its state or country when the name is shared ("Portland, OR", "Cambridge, UK"), and the time:
   `--when today | tomorrow | weekend | week | next-week | month` (default weekend).
2. Run `python3 "${CLAUDE_SKILL_DIR}/scripts/events.py" find Chicago --when weekend`.
   - `--topic concerts` narrows the search. Google shows its events listing for "events" and "concerts" in most cities;
     narrower topics ("comedy", "family") often get web pages instead, and the engine says so.
   - `--gl gb --hl en` searches Google UK. `--json` gives everything as JSON. `--demo` replays a real recorded list
     (Chicago, December 25, 2026) with no key.
3. If the engine says `HASDATA_API_KEY` is not set, tell the user to get a key at https://app.hasdata.com/sign-up (free plan:
   1,000 credits a month, no card) and set it in their shell, and offer `--demo` meanwhile. Never ask for the key in
   the chat, never print it, never write it to a file.
4. Show the list as printed. Offer `event-details` for one event, `event-calendar` for the ones they like, and
   `events-week` for today, the weekend and next week together. Numbers always refer to the last list shown.

## What it costs

| Run | Credits |
|---|---|
| `find` (one Google search) | 10 |
| The same search again in the same clock hour | 0, cached in `~/.events-nearby/cache` |

## The other commands

They sit next to this folder and call the same engine:

- `events-week`: today, this weekend and next week in one list.
- `event-details`: one event's description, the venue's address and rating, and the ticket sellers Google lists.
- `event-calendar`: events from the last list into an `.ics` file for any calendar app.

## Presenting results

1. Dates, times and venues are Google's listing. Never add an event, a time or a price that isn't in the output.
2. A "when" like "Dec 26, 2:00 PM" is local to the event. An event can have several shows; for the exact time and
   price, point to the seller's page through `event-details`.
3. Nothing is bought, booked or sent anywhere. The calendar file is written locally for the user to open.

## Demo

`--demo` reads real HasData responses recorded on December 25, 2026, in Chicago: events this weekend, today and next
week, concerts this weekend, and the details of Joffrey Ballet: The Nutcracker. Anything outside the recording stops
and says to set a key.
