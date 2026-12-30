<p align="center">
  <img src="docs/events-nearby.gif" width="100%" alt="An agent lists what's on in Chicago this week from Google's events listings: 23 events over 4 days, The Nutcracker's three ticket sellers with none marked official by Google, and three picks saved to a calendar file">
</p>
<p align="center"><sub>Real Google events listings recorded through HasData on December 25, 2026.</sub></p>

<h1 align="center">Events Nearby</h1>

<p align="center"><b>What's on in a city, from Google's own events listings: today, the weekend or the week ahead, with venues, ticket sellers and a calendar file.</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-22c55e" alt="MIT">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776ab" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/dependencies-none-0f172a" alt="No dependencies">
  <img src="https://img.shields.io/badge/Agent%20Skills-Claude%20Code%20%C2%B7%20Cursor%20%C2%B7%20Codex-f59e0b" alt="Agent Skills">
</p>

An events skill set for AI agents. Name a city and a time and it lists the events Google shows for it, sorted by start,
with their venues. Pick one and it gets the listing's description, the venue's address and Google rating, and the
ticket sellers Google lists, with the ones Google marks official. Pick a few and it writes a calendar file any calendar
app opens. Data comes from [HasData](https://hasdata.com) APIs. Nothing is bought, booked or sent anywhere.

## A real example

On December 25, 2026, in Chicago:

```
/events-week Chicago

23 events over 4 days (today: 7, this weekend: 9, next week: 8; an event in two listings counted once), by start:

| #  | When             | Event                                   | Venue                         |
| 1  | Dec 25, 11:00 AM | Christmas                               | O'Shaughnessy's Public House  |
| …
| 8  | Dec 26, 2:00 PM  | Joffrey Ballet: The Nutcracker          | Lyric Opera of Chicago        |
| 13 | Dec 26, 8:00 PM  | Navy Pier Fireworks                     | Navy Pier                     |
| …
| 19 | Dec 31, 7:00 PM  | A NIGHT OF GOOD FORTUNE                 | Avli on The Park              |
| …

/event-details 8

Joffrey Ballet - The Nutcracker
Where: 20 N Wacker Dr, Chicago, IL 60606
Venue on Google: Lyric Opera of Chicago 4.8★ from 2,900 reviews
Tickets: 3 sellers on Google's listing, none marked official by Google.

/event-calendar 8 13 19 --out weekend.ics
3 events · no request, 0 credits
```

Abridged. Google's listing put The Nutcracker at 2:00 PM on December 26, while the listing's own description of the
same event said 7:00PM, and none of the three ticket sellers carried Google's "official" mark. So the skill shows the
sellers as Google lists them and points to the seller's page for the time, instead of guessing.

Full output of every command: [docs/example.md](docs/example.md).

## Try it in ten seconds, without a key

```bash
git clone https://github.com/HasData/events-nearby-skill && cd events-nearby-skill
python3 skills/events-nearby/scripts/events.py week --demo
```

On Windows the command is `python` instead of `python3`. The demo replays the real responses behind the example
above. Nothing to install, no key, no credits.

## Install

```bash
npx skills add hasdata/events-nearby-skill
```

Then, in your agent:

```
/events-nearby "Austin, TX" --when weekend
```

or just ask: *"What's on in Seattle this weekend? Put the two best ones in my calendar."*

<details>
<summary>Claude Code plugin, and other agents</summary>

```
/plugin marketplace add https://github.com/HasData/events-nearby-skill
/plugin install events-nearby@hasdata-events-nearby
```

Commands then show up as `/events-nearby:events-nearby` and so on. For any other agent, clone the repo and point it at
`skills/`. Each command is a folder with a `SKILL.md`; all of them use the engine in
`skills/events-nearby/scripts/events.py`, so keep the folders together.

Without an agent, the engine is a plain command line tool:

```bash
python3 skills/events-nearby/scripts/events.py find "London" --when week --gl gb
python3 skills/events-nearby/scripts/events.py details 3
```
</details>

## Commands

| Command | What you get |
|---|---|
| `/events-nearby <city> --when <time>` | The events Google lists for today, tomorrow, the weekend, this week, next week or the month, by start, with venues |
| `/events-week <city>` | Today, this weekend and next week in one list, without repeats (about ten events per listing) |
| `/event-details <#>` | One event: the listing's description, the venue's address and rating, the event page, and the ticket sellers Google lists |
| `/event-calendar <#…>` | The events you pick, in an `.ics` file for any calendar app |

`--topic concerts` narrows a search: Google lists "events" and "concerts" in most cities, narrower topics less often.
Every command takes `--json` and `--demo`.

## HasData key and credits

Live data needs a HasData API key. The free plan gives **1,000 credits a month with no card**
([pricing](https://hasdata.com/prices)), and only successful requests are charged.

| Run | Credits |
|---|---|
| `/events-nearby` | 10 |
| `/events-week` | 30 |
| `/event-details` | 10 (20 when the event's token expired and its search runs again; the fresh tokens are kept) |
| `/event-calendar` | 0 |
| The same search again in the same clock hour | 0, it reads the cache |

So the free plan covers, for example, a weekly plan with three event details every week of the month (60 a week) and
plenty of single searches.

1. Sign up at [app.hasdata.com](https://app.hasdata.com/sign-up) and copy your API key.
2. Put it in your shell, not in a file inside the repo: `export HASDATA_API_KEY="your-key"` (PowerShell:
   `$env:HASDATA_API_KEY="your-key"`).
3. Ask your agent: `/events-nearby <your city>`.

## How it reads the events

- **Lists** are Google's events listing for "events in <city> <when>", sorted by start; the week merges three of them
  and shows an event once.
- **Times** are Google's date text, local to the event. An event with several shows can differ between the listing
  and the seller's page.
- **Ticket sellers** are the ones Google lists, with Google's "official" mark as it gives it. Sellers Google lists only
  behind its own redirect links are named without a link.
- **The calendar file** has local times without a time zone, Google's end time when it gives one (else two hours),
  and all-day entries for events without a time.

Every rule: [`skills/events-nearby/references/method.md`](skills/events-nearby/references/method.md).

## What it doesn't do

- It doesn't buy, book or reserve anything, and doesn't add to your calendar itself: it writes a file you open.
- It doesn't judge ticket sellers or prices; Google's listing has no prices.
- It keeps no phone numbers, emails or pictures: an email or a phone number in a listing's text becomes "[removed]".

## Data sources

All through [HasData](https://hasdata.com) APIs:

| API | What Events Nearby takes from it | Docs |
|---|---|---|
| [Google SERP API](https://hasdata.com/apis/google-serp-api) | Google's events listing for a search | [docs](https://docs.hasdata.com/apis/google-serp-api/quickstart) |
| [Google Events API](https://hasdata.com/apis/google-events-api) | one event's description, venue and ticket sellers | [docs](https://docs.hasdata.com/apis/google-serp/events) |

HasData isn't affiliated with Google or any venue, event or seller in the example; it reads public pages.

## What it sends and stores

- Requests go only to `api.hasdata.com`: the city and the time, event tokens, and your key in a header. No other APIs,
  no telemetry, no affiliate links.
- The key is read from `HASDATA_API_KEY`. It is never printed or written to disk.
- Local files live in `~/.events-nearby/` (set `EVENTS_NEARBY_HOME` to move them): a response cache and the last list
  (the demo keeps its own, `demo-last.json`).
  Calendar files go where you run the command, or to `--out`. Delete the folder to start over.

## Requirements

Python 3.9 or newer, standard library only.

## License

MIT.

Built by [HasData](https://hasdata.com), a cloud platform for extracting public web data. More skills for your agent:
[HasData/price-research-skill](https://github.com/HasData/price-research-skill) (is that discount real?),
[HasData/seo-research-skill](https://github.com/HasData/seo-research-skill) (why that page outranks yours),
[HasData/ai-visibility-skill](https://github.com/HasData/ai-visibility-skill) (does ChatGPT name your brand?),
[HasData/trend-radar-skill](https://github.com/HasData/trend-radar-skill),
[hasdata.com/integrations/agent-skills](https://hasdata.com/integrations/agent-skills) and
[HasData/agent-skills](https://github.com/HasData/agent-skills).
