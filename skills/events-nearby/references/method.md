# How Events Nearby reads Google's events

Everything below is what `scripts/events.py` does; every line of its output comes from these rules.

## Requests

| What | HasData API | Credits |
|---|---|---|
| The events Google lists for a search | Google SERP, `/scrape/google/serp` (`q` like `events in Chicago this weekend`, `gl=us`, `hl=en`), its `eventsResults` | 10 |
| One event's details | Google Events, `/scrape/google/events` (`pageToken` from the search's event) | 10 |

The search is "events in <city> <when>", where `when` is today, tomorrow, this weekend, this week, next week or this
month. `--topic` replaces "events"; a topic without a kind of event in it ("comedy") gets "events" after it. Google
shows its events listing for "events" and "concerts" in most cities and often not for narrower topics; then the list
is empty and the output says so.

Requests go one at a time; a `429` or a `5xx` waits and retries; a connection that fails is tried once more, a timeout
or an unreadable answer never (it may have been charged); a failed request costs nothing. Searches are cached for the
clock hour (UTC) in `~/.events-nearby/cache/<date-hour>/` (an event's token expires within minutes), details by the
day; a search with no events isn't cached; date-named folders older than three days are deleted. The last list made is
kept in `~/.events-nearby/last.json` with each event's own search, country and language, so `details` and `calendar`
can work on it by number; the demo keeps the list a demo run made in `demo-last.json` and otherwise uses the recorded
week.

The cache keeps, for each event: its position, Google's event id and token, title, date text, venue and the address
lines Google shows; for its details: the title, the listing's description, the street address, the event page, the
venue's name, rating, review count and website, and each ticket seller's name, link and whether Google marks it
official. No pictures, and no Google redirect links: a ticket seller Google lists only behind one is kept with its
name and its official mark, without the link. An email or a phone number in any text kept becomes "[removed]".

## Lists

- `find`: the events of one search, sorted by start time, then cut to `--rows`.
- `week`: three searches (today, this weekend, next week) merged; an event in two listings (same Google event id) is
  shown once; sorted by start.

A start is read from Google's date text: "Dec 26, 2:00 PM", "Sat, Dec 26, 2 – 4 PM" (with its end), "Dec 26, 14:00",
"Dec 26" (no time), "Dec 26 – 28" or "Dec 31 – Jan 4" (several days). A bare number without minutes or AM/PM isn't
read as a time. The text has no year: the year is the one that puts the date nearest to today, so "Dec 31" stays in
this year on New Year's Eve and "Jan 2" goes to the next. An event without a readable date goes last.

## Details

The event is the one at that number in the last list (or the one whose title shares the most words with what was
given; words of one letter don't count). Its token is sent to the Google Events API. A token lasts minutes; when the
API refuses the token (HTTP 400, 404, 410 or 422, or an error naming the token), the engine runs that event's own
search again with the list's country and language (10 credits), finds the event by its id, keeps the fresh tokens of
the whole list, and asks once more. An event without an id isn't retried.

Google's "official" mark on a ticket seller is shown as Google gives it, and the count includes sellers listed only
behind a redirect link. The engine doesn't judge sellers.

## Calendar

`calendar` writes an `.ics` file (iCalendar, RFC 5545: CRLF lines folded at 75 octets, `,;\` escaped) with the chosen
events of the last list: a start from Google's date text as local time without a time zone, Google's end when it gives
one or else two hours later, the venue as the location, and a note to check the time on the event page. An event with
a date but no time becomes an all-day entry, over several days for a date range; one without a date is left out, and
a pick with no dated event is an error. Nothing is sent: the file is written where you run it (or to `--out`, its
folder made if needed), before anything is reported.

## Demo

`--demo` replays real responses recorded through HasData on December 25, 2026, with the clock set to the time of the
recording and the last list being the week's. Event tokens are replaced with a placeholder (the demo finds details by
the event's id). `tools/make_demo.py` rebuilds the demo from a live run.
