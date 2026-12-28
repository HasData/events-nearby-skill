# Example output

Every command run with `--demo` on the HasData responses recorded on December 25, 2026. A live run prints the same
with the number of requests and credits instead of "demo data".

## events-nearby

Chicago this weekend, as Google lists it.

```
python3 events.py find --demo
```

### Events in Chicago, this weekend
Google's events listing for "events in Chicago this weekend" · demo data

**9 events at 9 venues**, by start:

| # | When | Event | Venue |
|---|---|---|---|
| 1 | Dec 25, 10:00 PM | The Second City's: Pandemonium, Please Hold | The Second City |
| 2 | Dec 26, 2:00 PM | Joffrey Ballet: The Nutcracker | Lyric Opera of Chicago |
| 3 | Dec 26, 2:00 PM | A Midsummer Night's Dream | Chicago Shakespeare Theater |
| 4 | Dec 26, 4:30 PM | ZooLights Presented by Invesco and ComEd | Lincoln Park Zoo |
| 5 | Dec 26, 6:00 PM | Bubble Wonderland | Copernicus Center |
| 6 | Dec 26, 7:30 PM | The Sound of Music | Cadillac Palace Theatre |
| 7 | Dec 26, 8:00 PM | Navy Pier Fireworks | Navy Pier |
| 8 | Dec 26, 9:00 PM | Le Bal D'Hiver w/Rutshelle Guillaume, DJ Stakz, & JoSoundtrack | Seven Star Venue |
| 9 | Dec 26, 9:00 PM | MX.PR.DR Saturdays 📍Las Fuentes | Las Fuentes |

Dates, times and venues are Google's listing. `details <#>` gets an event's description, address and where to buy tickets; `calendar <#…>` saves events to a calendar file.

## events-week

Chicago today, this weekend and next week in one list.

```
python3 events.py week --demo
```

### Chicago: today, this weekend and next week
Google's events listings · demo data

**23 events over 4 days** (today: 7, this weekend: 9, next week: 8; an event in two listings counted once), by start:

| # | When | Event | Venue |
|---|---|---|---|
| 1 | Dec 25, 11:00 AM | Christmas | O'Shaughnessy's Public House |
| 2 | Dec 25, 2:00 PM | Christmas Day Celebration | Artango Bar & Steakhouse |
| 3 | Dec 25, 6:00 PM | Bubble Wonderland | Copernicus Center |
| 4 | Dec 25, 7:30 PM | "Nativity in Black" | ETA Creative Arts Foundation |
| 5 | Dec 25, 7:30 PM | Candle Making at Color Cocktail Factory, Chicago | Color Cocktail Factory Pottery,… |
| 6 | Dec 25, 8:00 PM | Slay Belles | Hamburger Mary's - Chicago |
| 7 | Dec 25, 10:00 PM | The Second City's: Pandemonium, Please Hold | The Second City |
| 8 | Dec 26, 2:00 PM | Joffrey Ballet: The Nutcracker | Lyric Opera of Chicago |
| 9 | Dec 26, 2:00 PM | A Midsummer Night's Dream | Chicago Shakespeare Theater |
| 10 | Dec 26, 4:30 PM | ZooLights Presented by Invesco and ComEd | Lincoln Park Zoo |
| 11 | Dec 26, 6:00 PM | Bubble Wonderland | Copernicus Center |
| 12 | Dec 26, 7:30 PM | The Sound of Music | Cadillac Palace Theatre |
| 13 | Dec 26, 8:00 PM | Navy Pier Fireworks | Navy Pier |
| 14 | Dec 26, 9:00 PM | Le Bal D'Hiver w/Rutshelle Guillaume, DJ Stakz, & JoSoundtrack | Seven Star Venue |
| 15 | Dec 26, 9:00 PM | MX.PR.DR Saturdays 📍Las Fuentes | Las Fuentes |
| 16 | Dec 28, 10:00 AM | Wintrust Winter WonderFest | Navy Pier |
| 17 | Dec 28, 7:00 PM | Best of the Second City | The Second City |
| 18 | Dec 28, 9:00 PM | A Drunk Christmas Carol | The Lion Theater in Chicago |
| 19 | Dec 31, 7:00 PM | A NIGHT OF GOOD FORTUNE | Avli on The Park |
| 20 | Dec 31, 8:00 PM | New Year's Eve at The Bassment | The Bassment - Chicago |
| 21 | Dec 31, 9:00 PM | NYE Party 2026 | Electric Shuffle Chicago |
| 22 | Dec 31, 9:00 PM | VIP for 4 - NYE @ Raised! | RAISED / An Urban Rooftop Bar |
| 23 | Dec 31, 9:00 PM | Isaac with Flare, Hashtom | LOFT 22 |

`details <#>` and `calendar <#…>` work on this list.

## event-details

Number 8 of that list.

```
python3 events.py details --demo
```

### Joffrey Ballet - The Nutcracker
Dec 26, 2:00 PM · Lyric Opera of Chicago · demo data

> Buy Joffrey Ballet - The Nutcracker tickets at Lyric Opera House Chicago in Chicago, IL on 12/26/26 (Sat) at 7:00PM.
(the listing's own words)

**Where:** 20 N Wacker Dr, Chicago, IL 60606
**Venue on Google:** Lyric Opera of Chicago 4.8★ from 2,900 reviews
**Event page:** https://www.axs.com/uk/events/1454235

**Tickets: 3 sellers on Google's listing, none marked official by Google.**

- AXS: https://www.axs.com/uk/events/1454235
- Chicago Theater: https://www.chicago-theater.com/shows/civic-opera-house/joffrey-ballet-the-nutcracker/tickets/seating?performance_id=6743733&performance_time=2026-12-26T14:00:00+00:00
- XNow: listed behind a Google redirect link, not shown

Times can differ between the listing and the event page (an event with several shows); check the seller's page before buying. Nothing is bought or booked from here.

## event-calendar

Numbers 8, 13 and 19 into a calendar file.

```
python3 events.py calendar --demo --out weekend.ics
```

### Calendar file: weekend.ics
3 events · no request, 0 credits

- Joffrey Ballet: The Nutcracker · Dec 26, 2:00 PM
- Navy Pier Fireworks · Dec 26, 8:00 PM
- A NIGHT OF GOOD FORTUNE · Dec 31, 7:00 PM

Times are local to the event, as Google lists them; an event gets Google's end time when it gives one, else two hours, and an event without a time is an all-day entry. Open the file in your calendar app to add them. Nothing is sent anywhere.

The file it wrote, `weekend.ics`:

```
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//HasData//events-nearby-skill//EN
CALSCALE:GREGORIAN
BEGIN:VEVENT
UID:3810f236b5c3a41e@events-nearby
DTSTAMP:20261225T125612Z
DTSTART:20261226T140000
DTEND:20261226T160000
SUMMARY:Joffrey Ballet: The Nutcracker
LOCATION:Lyric Opera of Chicago\, Chicago\, IL
DESCRIPTION:From Google events listing: Dec 26\, 2:00 PM. Check the time on
  the event page.
END:VEVENT
BEGIN:VEVENT
UID:a5973a724c666a02@events-nearby
DTSTAMP:20261225T125612Z
DTSTART:20261226T200000
DTEND:20261226T220000
SUMMARY:Navy Pier Fireworks
LOCATION:Navy Pier\, Chicago\, IL
DESCRIPTION:From Google events listing: Dec 26\, 8:00 PM. Check the time on
  the event page.
END:VEVENT
BEGIN:VEVENT
UID:53ca666ed4aa1ccf@events-nearby
DTSTAMP:20261225T125612Z
DTSTART:20261231T190000
DTEND:20261231T210000
SUMMARY:A NIGHT OF GOOD FORTUNE
LOCATION:Avli on The Park\, Chicago\, IL
DESCRIPTION:From Google events listing: Dec 31\, 7:00 PM. Check the time on
  the event page.
END:VEVENT
END:VCALENDAR
```
