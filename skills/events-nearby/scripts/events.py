#!/usr/bin/env python3
"""Events Nearby: what's on in a city, from Google's own events listings. A city and a time get the events Google
shows, with their dates and venues; one event gets its description, the venue's address and rating, and the places
Google lists to buy tickets; today, the weekend and next week come as one list; and any list goes into a calendar file.
Through HasData APIs. Nothing is bought, booked or sent anywhere.

Python 3.9+, standard library only. Reads the key from HASDATA_API_KEY and never prints or stores it.

    python events.py find Chicago --when weekend
    python events.py details 1
    python events.py week Chicago
    python events.py calendar 1 3 5 --out weekend.ics

Add --demo to run on recorded responses without a key, --json for machine-readable output.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

VERSION = "0.1.0"
API = "https://api.hasdata.com"
HERE = Path(__file__).resolve().parent
DEMO_DIR = HERE.parent / "demo"
HOME = Path(os.environ.get("EVENTS_NEARBY_HOME") or (Path.home() / ".events-nearby"))
NOW = datetime.now(timezone.utc)

CREDITS = {"serp": 10, "event": 10}
PATHS = {"serp": "/scrape/google/serp", "event": "/scrape/google/events"}
WHEN = {"today": "today", "tomorrow": "tomorrow", "weekend": "this weekend", "week": "this week", "next-week": "next week",
        "month": "this month"}
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}


class EventsError(Exception):
    pass


# --------------------------------------------------------------------------- storage

def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def sig_file(kind: str, params: dict) -> str:
    keep = {k: v for k, v in params.items() if k != "pageToken"}
    if "pageToken" in params:
        keep["event"] = params.get("_id") or hashlib.sha1(params["pageToken"].encode("utf-8")).hexdigest()
    keep.pop("_id", None)
    raw = json.dumps(keep, sort_keys=True, ensure_ascii=False)
    return f"{kind}-{hashlib.sha1(raw.encode('utf-8')).hexdigest()[:12]}.json"


# --------------------------------------------------------------------------- client

PHONE = re.compile(r"\(?\b[2-9]\d{2}\)?[ .-]\d{3}[ .-]\d{4}\b|\+\d{1,3}[ .-]?\(?\d{2,4}\)?[ .-]\d{2,4}[ .-]\d{2,4}")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def scrub(x):
    """No contact details in what is kept or shown: an email or a phone number in a text becomes [removed]."""
    if isinstance(x, dict):
        return {k: (v if k in ("token", "link", "website") else scrub(v)) for k, v in x.items()}
    if isinstance(x, list):
        return [scrub(v) for v in x]
    if isinstance(x, str):
        return PHONE.sub("[removed]", EMAIL.sub("[removed]", x))
    return x


def trim(kind: str, d: dict) -> dict:
    """What the commands use: no pictures, no phone numbers or emails, no Google redirect links."""
    return scrub(_trim(kind, d))


def _trim(kind: str, d: dict) -> dict:
    if kind == "serp":
        evs = []
        for e in d.get("eventsResults") or []:
            dt = e.get("date") or {}
            evs.append({"pos": e.get("position"), "id": e.get("eventId"), "title": e.get("title"), "when": dt.get("when"),
                        "start": dt.get("startDate"), "venue": (e.get("venue") or {}).get("name"),
                        "place": [a for a in e.get("address") or [] if a], "token": e.get("pageToken")})
        return {"events": evs}
    if kind == "event":
        x = d.get("eventDetails") or {}
        v = x.get("venue") or {}
        real = lambda u: u and "google.com/goto" not in u
        return {"title": x.get("title"), "description": x.get("description"), "address": [a for a in x.get("address") or [] if a],
                "link": x.get("link") if real(x.get("link")) else None,
                "venue": {"name": v.get("name"), "rating": v.get("rating"), "reviews": v.get("reviews"),
                          "website": v.get("website") if real(v.get("website")) else None},
                "tickets": [{"source": t.get("source"), "link": t.get("link"), "official": bool(t.get("official"))}
                            for t in x.get("ticketInfo") or [] if real(t.get("link"))],
                "tickets_hidden": [{"source": t.get("source"), "official": bool(t.get("official"))}
                                   for t in x.get("ticketInfo") or [] if not real(t.get("link")) and t.get("source")]}
    return d


class Client:
    """One request at a time. Searches are cached for the hour (event tokens expire in minutes), details for the day."""

    def __init__(self, demo: bool = False):
        self.demo = demo
        self.key = os.environ.get("HASDATA_API_KEY", "").strip()
        self.calls, self.credits, self.cached = 0, 0, 0

    def need_key(self):
        if not self.demo and not self.key:
            raise EventsError("HASDATA_API_KEY is not set.\n"
                              "Get a key at https://app.hasdata.com/sign-up (the free plan gives 1,000 credits a month, no card),\n"
                              "then: export HASDATA_API_KEY=\"your-key\"\nOr try the recorded demo first: add --demo.")

    def get(self, kind: str, params: dict, fresh: bool = False):
        params = {k: v for k, v in params.items() if v not in (None, "", False)}
        name = sig_file(kind, params)
        if self.demo:
            data = load_json(DEMO_DIR / "responses" / name, None)
            if data is None:
                return None, "not in the demo recording; set HASDATA_API_KEY to fetch it live"
            self.cached += 1
            return data, None
        prune_cache()
        folder = NOW.strftime("%Y-%m-%d-%H") if kind == "serp" else NOW.strftime("%Y-%m-%d")
        path = HOME / "cache" / folder / name
        data = None if fresh else load_json(path, None)
        if data is not None:
            self.cached += 1
            return data, None
        self.need_key()
        data, err = self.request(PATHS[kind], {k: v for k, v in params.items() if not k.startswith("_")})
        if err is None and isinstance(data, dict) and data.get("error"):
            return None, re.sub(r"\s+", " ", str(data["error"]))[:200]
        if err is None:
            self.calls += 1
            self.credits += CREDITS[kind]
            data = trim(kind, data)
            if data.get("events") or data.get("title"):
                save_json(path, data)
        return data, err

    def request(self, path, params):
        url = API + path + "?" + urllib.parse.urlencode(params)
        headers = {"x-api-key": self.key, "User-Agent": f"events-nearby-skill/{VERSION}"}
        last = ""
        for attempt in range(3):
            req = urllib.request.Request(url, headers=headers, method="GET")
            try:
                with urllib.request.urlopen(req, timeout=90) as r:
                    raw = r.read()
                    return (json.loads(raw) if raw else {}), None
            except urllib.error.HTTPError as e:
                detail = re.sub(r"\s+", " ", e.read()[:300].decode("utf-8", "replace"))
                if e.code == 401:
                    return None, "HTTP 401: the API key was rejected"
                last = f"HTTP {e.code}: {detail}"
                if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                    time.sleep(5 * (attempt + 1))
                    continue
                return None, last
            except ValueError:
                return None, "the answer couldn't be read; try again in a minute"
            except (TimeoutError, OSError) as e:
                reason = getattr(e, "reason", e)
                if isinstance(e, urllib.error.URLError) and not isinstance(reason, (TimeoutError, socket.timeout)) and attempt == 0:
                    last = f"network error: {reason}"
                    time.sleep(4)
                    continue
                return None, f"network error: {reason}"
        return None, last


def prune_cache():
    global _PRUNED
    if _PRUNED:
        return
    _PRUNED = True
    edge = (NOW - timedelta(days=3)).strftime("%Y-%m-%d")
    for d in (HOME / "cache").glob("*") if (HOME / "cache").exists() else []:
        if d.is_dir() and re.fullmatch(r"\d{4}-\d{2}-\d{2}(-\d{2})?", d.name) and d.name[:10] < edge:
            shutil.rmtree(d, ignore_errors=True)


_PRUNED = False


# --------------------------------------------------------------------------- shared pieces

KINDS = ("event", "show", "concert", "festival", "game", "class", "workshop", "market", "party", "parties", "performance",
         "exhibition", "tour", "fair", "match", "night", "movie", "play")


def query_of(what: str, city: str, when: str) -> str:
    """Google shows its events listing for "<kind of event> in <city> <when>"; a bare interest ("comedy", "family")
    gets "events" after it so the listing comes up."""
    w = what.strip()
    if not any(k in w.lower() for k in KINDS):
        w += " events"
    return f"{w} in {city} {WHEN[when]}".strip()


def search(client, q: str, gl: str, hl: str) -> dict:
    data, err = client.get("serp", {"q": q, "gl": gl, "hl": hl})
    if err:
        raise EventsError(f"Google search: {err}")
    return data


def last_path(client) -> Path:
    """The last list: ~/.events-nearby/last.json; in the demo, the list a demo run made (demo-last.json) or else the
    recorded week."""
    if client.demo:
        mine = HOME / "demo-last.json"
        return mine if mine.exists() else DEMO_DIR / "last.json"
    return HOME / "last.json"


def remember(client, rep: dict):
    save_json(HOME / ("demo-last.json" if client.demo else "last.json"), rep)


MON_RE = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?"
TIME_RE = r"(\d{1,2})(?::(\d{2}))?\s*([AaPp]\.?[Mm]\.?)?"


def nearest(mon: int, d: int):
    """The date with that month and day nearest to today (Google's text has no year)."""
    best = None
    for y in (NOW.year - 1, NOW.year, NOW.year + 1):
        try:
            c = date(y, mon, d)
        except ValueError:
            continue
        if best is None or abs((c - NOW.date()).days) < abs((best - NOW.date()).days):
            best = c
    return best


def clock(h, mi, ap):
    """(hour, minute) from '2', '30', 'PM'; a bare number with neither minutes nor AM/PM isn't a time."""
    if h is None or (mi is None and not ap):
        return None
    h, mi = int(h), int(mi or 0)
    if ap:
        if not 1 <= h <= 12:
            return None
        h = h % 12 + (12 if ap[0].lower() == "p" else 0)
    return (h, mi) if h < 24 and mi < 60 else None


def when_of(e: dict) -> dict | None:
    """Google's date text ('Dec 26, 2:00 PM', 'Sat, Dec 26, 2 – 4 PM', 'Dec 26, 14:00', 'Dec 26 – 28', 'Dec 31 – Jan 4')
    as {start, end, timed}: naive local datetimes; end is None when Google gives none. None without a date."""
    text = e.get("when") or ""
    m = re.search(MON_RE + r"\s+(\d{1,2})\b", text)
    if not m:
        return None
    day1 = nearest(MONTHS[m.group(1).lower()], int(m.group(2)))
    if not day1:
        return None
    rest = text[m.end():]
    t = re.match(r"\s*,?\s*" + TIME_RE + r"(?:\s*[–-]\s*" + TIME_RE + r")?", rest)
    if t:
        a1, a2 = t.group(3), t.group(6)
        c1 = clock(t.group(1), t.group(2), a1 or a2)
        if c1:
            start = datetime(day1.year, day1.month, day1.day, *c1)
            c2 = clock(t.group(4), t.group(5), a2 or a1) if t.group(4) else None
            end = datetime(day1.year, day1.month, day1.day, *c2) if c2 else None
            if end and end <= start:
                end += timedelta(days=1)
            return {"start": start, "end": end, "timed": True}
    r = re.match(r"\s*[–-]\s*(?:" + MON_RE + r"\s+)?(\d{1,2})\b(?!\s*(?::|[AaPp]\.?[Mm]))", rest)
    end = None
    if r:
        mon2 = MONTHS[r.group(1).lower()] if r.group(1) else day1.month
        y2 = day1.year + (1 if mon2 < day1.month else 0)
        try:
            end = datetime(y2, mon2, int(r.group(2)))
        except ValueError:
            end = None
    return {"start": datetime(day1.year, day1.month, day1.day), "end": end, "timed": False}


def start_of(e: dict):
    w = when_of(e)
    return w["start"] if w else None


def demo_meta() -> dict:
    return load_json(DEMO_DIR / "meta.json", {})


def demo_note(client):
    if client.demo:
        return [f"> DEMO: real HasData responses recorded on {demo_meta().get('recorded_at', '')[:10]}. Live data needs HASDATA_API_KEY.", ""]
    return []


def cost_line(client):
    if client.demo:
        return "demo data"
    bits = [f"{client.calls} {'request' if client.calls == 1 else 'requests'}, {client.credits} {'credit' if client.credits == 1 else 'credits'}"]
    if client.cached:
        bits.append(f"{client.cached} from the cache")
    return ", ".join(bits)


def json_out(client, d):
    return json.dumps(dict(d, demo=client.demo, credits=client.credits), ensure_ascii=False, indent=1, default=str)


def cut(s: str, n: int) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def table(evs: list) -> list:
    L = ["| # | When | Event | Venue |", "|---|---|---|---|"]
    for i, e in enumerate(evs, 1):
        L.append(f"| {i} | {cut(e.get('when') or e.get('start') or '', 30)} | {cut(e['title'], 70).replace('|', '/')} | "
                 f"{cut(e.get('venue') or ', '.join(e.get('place') or []), 40).replace('|', '/')} |")
    return L


def pick(client, ref: str) -> tuple:
    """An event of the last list by its number, or by words of its title."""
    rep = load_json(last_path(client), None)
    if not rep or not rep.get("events"):
        raise EventsError("no list yet: run `find <city>` first.")
    evs = rep["events"]
    if re.fullmatch(r"[0-9]+", ref):
        i = int(ref)
        if not 1 <= i <= len(evs):
            raise EventsError(f"the last list has {len(evs)} events; pick 1 to {len(evs)}.")
        return rep, evs[i - 1]
    ws = lambda t: {w for w in re.findall(r"[a-z0-9]+", t.lower()) if len(w) > 1}
    words = ws(ref)
    best = max(evs, key=lambda e: (len(words & ws(e["title"])), ref.lower() in e["title"].lower()))
    if not words & ws(best["title"]):
        raise EventsError(f'no event in the last list matches "{ref}".')
    return rep, best


# --------------------------------------------------------------------------- commands

def cmd_find(args, client):
    city = " ".join(args.city).strip()
    if not city:
        raise EventsError('find takes a city: find Chicago --when weekend')
    q = query_of(args.topic or "events", city, args.when)
    data = search(client, q, args.gl, args.hl)
    evs = sorted(data.get("events") or [], key=lambda e: (start_of(e) or datetime.max))[: args.rows]
    rep = {"city": city, "when": args.when, "topic": args.topic, "query": q, "gl": args.gl, "hl": args.hl,
           "searched_at": NOW.isoformat(), "events": evs}
    remember(client, rep)
    if args.json:
        return json_out(client, {k: v for k, v in rep.items()} | {"events": [{k: v for k, v in e.items() if k != "token"} for e in evs]})
    L = demo_note(client) + [f"# {args.topic.capitalize() if args.topic else 'Events'} in {city}, {WHEN[args.when]}",
                             f"Google's events listing for \"{q}\" · {cost_line(client)}", ""]
    if not evs:
        L += [f"Google shows no events listing for that search. Google lists events for \"events\" and \"concerts\" in most "
              f"cities; narrower topics often get web pages instead. Try without --topic, --when week, or the city with its "
              f"state (\"Portland, OR\")."]
        return "\n".join(L)
    venues = {e.get("venue") for e in evs if e.get("venue")}
    L += [f"**{len(evs)} events at {len(venues)} venues**, by start:", ""] + table(evs)
    L += ["", "Dates, times and venues are Google's listing. `details <#>` gets an event's description, address and where "
          "to buy tickets; `calendar <#…>` saves events to a calendar file."]
    return "\n".join(L)


def cmd_week(args, client):
    city = " ".join(args.city).strip()
    if not city:
        raise EventsError("week takes a city: week Chicago")
    windows = ["today", "weekend", "next-week"]
    seen, merged, per = set(), [], {}
    for w in windows:
        data = search(client, query_of("events", city, w), args.gl, args.hl)
        per[w] = len(data.get("events") or [])
        for e in data.get("events") or []:
            k = e.get("id") or (e["title"].lower(), e.get("when"))
            if k in seen:
                continue
            seen.add(k)
            merged.append(dict(e, query=query_of("events", city, w)))
    merged.sort(key=lambda e: (start_of(e) or datetime.max))
    rep = {"city": city, "when": "week", "windows": windows, "per_window": per, "gl": args.gl, "hl": args.hl,
           "searched_at": NOW.isoformat(), "events": merged}
    remember(client, rep)
    if args.json:
        return json_out(client, dict(rep, events=[{k: v for k, v in e.items() if k != "token"} for e in merged]))
    L = demo_note(client) + [f"# {city}: today, this weekend and next week", f"Google's events listings · {cost_line(client)}", ""]
    if not merged:
        L.append("Google shows no events listing for this city. Try it with its state or country (\"Portland, OR\").")
        return "\n".join(L)
    days = {}
    for e in merged:
        st = start_of(e)
        days.setdefault(st.date() if st else None, []).append(e)
    L += [f"**{len(merged)} events over {len([d for d in days if d])} days** (" + ", ".join(f"{WHEN[w]}: {n}" for w, n in per.items())
          + "; an event in two listings counted once), by start:", "", "| # | When | Event | Venue |", "|---|---|---|---|"]
    for i, e in enumerate(merged, 1):
        L.append(f"| {i} | {cut(e.get('when') or e.get('start') or '', 30)} | {cut(e['title'], 66).replace('|', '/')} | {cut(e.get('venue') or '', 36).replace('|', '/')} |")
    L += ["", "`details <#>` and `calendar <#…>` work on this list."]
    return "\n".join(L)


def cmd_details(args, client):
    ref = " ".join(args.event).strip()
    if not ref:
        raise EventsError("details takes an event's number in the last list, or words of its title: details 3")
    rep, e = pick(client, ref)
    if not e.get("token"):
        raise EventsError("that event came without a Google token; run the search again.")
    data, err = client.get("event", {"pageToken": e["token"], "_id": e.get("id")})
    if err and not client.demo and e.get("id") and re.search(r"(?i)token|expired|invalid|HTTP 4(00|04|10|22)", err):
        # a token lasts minutes: the same search once more, the same event by its id, and one more try
        q = e.get("query") or rep.get("query") or query_of(rep.get("topic") or "events", rep["city"], rep["when"])
        fresh, ferr = client.get("serp", {"q": q, "gl": rep.get("gl", args.gl), "hl": rep.get("hl", args.hl)}, fresh=True)
        if ferr:
            raise EventsError(f"Google search: {ferr}")
        tokens = {x.get("id"): x.get("token") for x in fresh.get("events") or [] if x.get("id")}
        if not tokens.get(e["id"]):
            raise EventsError("Google's listing no longer shows that event.")
        for x in rep["events"]:
            if x.get("id") in tokens:
                x["token"] = tokens[x["id"]]
        remember(client, rep)
        data, err = client.get("event", {"pageToken": tokens[e["id"]], "_id": e["id"]})
    if err:
        raise EventsError(f"Google Events: {err}")
    if args.json:
        return json_out(client, {"event": {k: v for k, v in e.items() if k != "token"}, "details": data})
    v = data.get("venue") or {}
    L = demo_note(client) + [f"# {data.get('title') or e['title']}", f"{e.get('when') or ''} · {e.get('venue') or ''} · {cost_line(client)}", ""]
    if data.get("description"):
        L += [f"> {cut(data['description'], 500)}", "(the listing's own words)", ""]
    if data.get("address"):
        L.append(f"**Where:** {', '.join(data['address'])}")
    if v.get("rating"):
        n = v.get("reviews")
        L.append(f"**Venue on Google:** {v.get('name') or ''} {v['rating']}★" + (f" from {n:,} reviews" if isinstance(n, int) else ""))
    if data.get("link"):
        L.append(f"**Event page:** {data['link']}")
    L.append("")
    tk = data.get("tickets") or []
    hid = [h if isinstance(h, dict) else {"source": h, "official": None} for h in data.get("tickets_hidden") or []]
    if tk or hid:
        allk = len(tk) + len(hid)
        off = sum(1 for t in tk + hid if t.get("official"))
        unknown = any(h.get("official") is None for h in hid)
        L += [f"**Tickets: {allk} {'seller' if allk == 1 else 'sellers'} on Google's listing, "
              f"{off if off else 'none'} marked official by Google{' (of those it says)' if unknown else ''}.**", ""]
        L += [f"- {t['source']}{' (official)' if t['official'] else ''}: {t['link']}" for t in tk]
        L += [f"- {h['source']}{' (official)' if h.get('official') else ''}: listed behind a Google redirect link, not shown" for h in hid]
        L.append("")
    L += ["Times can differ between the listing and the event page (an event with several shows); check the seller's page "
          "before buying. Nothing is bought or booked from here."]
    return "\n".join(L)


def fold(line: str) -> list:
    """RFC 5545 line folding: at most 75 octets a line, continuation lines start with a space, never inside a
    UTF-8 character."""
    out, cur, size = [], "", 0
    for ch in line:
        b = len(ch.encode("utf-8"))
        if size + b > (75 if not out else 74):
            out.append(cur)
            cur, size = "", 0
        cur += ch
        size += b
    out.append(cur)
    return [out[0]] + [" " + x for x in out[1:]]


def ics_text(evs: list, city: str) -> str:
    esc = lambda s: re.sub(r"([,;\\])", r"\\\1", (s or "")).replace("\r", " ").replace("\n", " ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//HasData//events-nearby-skill//EN", "CALSCALE:GREGORIAN"]
    stamp = NOW.strftime("%Y%m%dT%H%M%SZ")
    for e in evs:
        w = when_of(e)
        if not w:
            continue
        st = w["start"]
        uid = hashlib.sha1(f"{e.get('id')}|{e['title']}|{st:%Y%m%dT%H%M}".encode()).hexdigest()[:16] + "@events-nearby"
        lines += ["BEGIN:VEVENT", f"UID:{uid}", f"DTSTAMP:{stamp}"]
        if w["timed"]:
            end = w["end"] or st + timedelta(hours=2)
            lines += [f"DTSTART:{st:%Y%m%dT%H%M%S}", f"DTEND:{end:%Y%m%dT%H%M%S}"]
        else:
            last = w["end"] if w["end"] and w["end"] >= st else st
            lines += [f"DTSTART;VALUE=DATE:{st:%Y%m%d}", f"DTEND;VALUE=DATE:{last + timedelta(days=1):%Y%m%d}"]
        lines += [f"SUMMARY:{esc(e['title'])}", f"LOCATION:{esc(', '.join(e.get('place') or [e.get('venue') or city]))}",
                  f"DESCRIPTION:{esc('From Google events listing: ' + (e.get('when') or '') + '. Check the time on the event page.')}",
                  "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "".join(x + "\r\n" for line in lines for x in fold(line))


def cmd_calendar(args, client):
    rep = load_json(last_path(client), None)
    if not rep or not rep.get("events"):
        raise EventsError("no list yet: run `find <city>` first.")
    evs = rep["events"]
    if args.events:
        try:
            idx = sorted({int(x) for x in args.events})
        except ValueError:
            raise EventsError("calendar takes event numbers from the last list: calendar 1 3 5")
        bad = [i for i in idx if not 1 <= i <= len(evs)]
        if bad:
            raise EventsError(f"the last list has {len(evs)} events; {bad[0]} isn't one of them.")
        chosen = [evs[i - 1] for i in idx]
    else:
        chosen = evs
    text = ics_text(chosen, rep.get("city") or "")
    n = text.count("BEGIN:VEVENT")
    if not n:
        raise EventsError("none of those events has a date Google gives, so there's nothing to put in a calendar.")
    out = Path(args.out or f"events-{re.sub(r'[^a-z0-9]+', '-', (rep.get('city') or 'city').lower()).strip('-')}.ics")
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8", newline="")
    except OSError as e:
        raise EventsError(f"couldn't write {out}: {e.strerror or e}")
    if args.json:
        return json_out(client, {"file": str(out.resolve()), "events": n, "skipped": len(chosen) - n})
    L = demo_note(client) + [f"# Calendar file: {out}", f"{n} {'event' if n == 1 else 'events'} · no request, 0 credits", ""]
    for e in chosen:
        st = start_of(e)
        L.append(f"- {e['title']} · {e.get('when') or 'no date'}" + ("" if st else " (left out: Google gave no date)"))
    L += ["", "Times are local to the event, as Google lists them; an event gets Google's end time when it gives one, else "
          "two hours, and an event without a time is an all-day entry. Open the file in your calendar app to add them. "
          "Nothing is sent anywhere."]
    return "\n".join(L)


# --------------------------------------------------------------------------- cli

def build_parser():
    ap = argparse.ArgumentParser(prog="events.py", description="Events Nearby by HasData: what's on in a city, from Google's events listings.")
    ap.add_argument("--version", action="version", version=f"events-nearby-skill {VERSION}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--demo", action="store_true", help="run on recorded responses, no key needed")
        p.add_argument("--json", action="store_true", help="machine-readable output")
        p.add_argument("--gl", default="us", help="Google country, two letters (default us)")
        p.add_argument("--hl", default="en", help="Google language (default en)")

    p = sub.add_parser("find", help="events in a city")
    p.add_argument("city", nargs="*")
    p.add_argument("--when", choices=list(WHEN), default="weekend")
    p.add_argument("--topic", help='"concerts" works in most cities; narrower topics often get no listing')
    p.add_argument("--rows", type=int, default=20)
    common(p)
    p = sub.add_parser("week", help="today, this weekend and next week in one list")
    p.add_argument("city", nargs="*")
    common(p)
    p = sub.add_parser("details", help="one event from the last list: description, address, tickets")
    p.add_argument("event", nargs="*", help="its number in the last list, or words of its title")
    common(p)
    p = sub.add_parser("calendar", help="events from the last list into an .ics calendar file")
    p.add_argument("events", nargs="*", help="numbers from the last list (all when none)")
    p.add_argument("--out", help="file to write (default events-<city>.ics)")
    common(p)
    return ap


def fill_demo(args):
    for k, v in (demo_meta().get(args.cmd) or {}).items():
        if getattr(args, k, None) in (None, []):
            setattr(args, k, v.split() if k in ("city", "event") and isinstance(v, str) else v)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    if args.demo:
        fill_demo(args)
        global NOW
        at = demo_meta().get("recorded_at")
        if at:
            NOW = datetime.fromisoformat(at.replace("Z", "+00:00"))
    if getattr(args, "rows", 1) < 1:
        print("Error: --rows takes 1 or more.", file=sys.stderr)
        return 1
    client = Client(demo=args.demo)
    cmds = {"find": cmd_find, "week": cmd_week, "details": cmd_details, "calendar": cmd_calendar}
    try:
        out = cmds[args.cmd](args, client)
    except EventsError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
