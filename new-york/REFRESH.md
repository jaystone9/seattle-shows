# New York venue refresh

Added Nov 30, 2026 (Jay: build New York as big as Chicago). One file per venue in `new-york/shows/`. Same
content rules as the other cities: concerts by real artists only; no comedy, podcasts, talks, film nights,
tribute or cover acts, theme/dance/DJ parties, karaoke, open mics, jams, weekly residencies, showcases,
festivals-as-a-whole, benefits, holiday pops or family shows.

> **Show links (Jay, Dec 11, 2026).** JamBase, Songkick, Bandsintown and ConcertFix are fine for *finding* shows, but never as the show's `url`: readers land on a page with no tickets. Put the ticket page (TicketWeb, Opendate, DICE, AXS, the venue's own event page, etc.) in `url`; if you can't find one, still use the aggregator url — `build_site.py` swaps it for the venue's own site, and the calendar feed leaves it out.

## Sources (first collection, Nov 30, 2026)
- **JamBase venue pages** (`https://www.jambase.com/venue/<slug>`) are the main source and list about five
  months with openers, but rarely times. Watch for same-name venues in other cities: `brooklyn-bowl` is
  Nashville, `purgatory` is Cincinnati (use `purgatory-new-york-city`), `rough-trade-nyc` is the old Brooklyn
  store (the live room is "Rough Trade Below" at 30 Rockefeller Plaza).
- **Venue sites that worked:** elsewhere.club (3 pages; rooms "Hall" and "Zone One"),
  brooklyn.brooklynbowl.com/shows/all (with doors/start), petescandystore.com/calendar (one entry per set).
- **Songkick** for The Town Hall, Carnegie Hall (Stern / Zankel pages), Brooklyn Monarch, United Palace.
- **Did not load:** mercuryeastpresents.com (Bowery Ballroom, Mercury Lounge, Music Hall of Williamsburg,
  Terminal 5), carnegiehall.org, thetownhall.org calendar, apollotheater.org, Market Hotel's own calendar.

## Venue notes
- Music Hall of Williamsburg: JamBase and Songkick stop early; expect gaps until the Mercury East site loads.
- Apollo Theater: no usable calendar found on the first pass (file is empty). Check again.
- Carnegie Hall: professional concerts only, conductor and soloists in "(with …)". Drop student orchestras,
  galas, New York Pops holiday shows, comedy.
- Village Vanguard / Blue Note: named weeklong bookings, one entry per night; drop house big band nights,
  late-night jams and brunch. Exception (Jay, Nov 30, 2026): keep a special Vanguard Jazz Orchestra run such as
  the Feb 2–7, 2027 61st-anniversary week; only its regular Monday nights count as the residency.
- Rockwood: rooms "Stage 1" / "Stage 2"; drop recurring residencies.

## Closed, removed from the venue list (Nov 30, 2026)
Brooklyn Made (closed Mar 2025), Our Wicked Lady (closed Jul 2025), Knitting Factory Brooklyn (closed 2022).
Rockwood Music Hall (closed Nov 2024). Bowery Electric is now Bowery Palace (same address, renamed Jan 2026).
Union Hall removed the same day: no concerts in six months of listings (comedy, karaoke, dance parties).

## Dropped on the first pass (examples)
Brooklyn Bowl tributes (Taper's Choice, Zoso, Bruce In The USA, Dead Bowl nights, Red NOT Chili Peppers),
Rock & Roll Playhouse family shows, Broadway Rave; Union Pool's Monday Rev. Vince Anderson residency; Elsewhere
DJ/party nights; TV Eye karaoke and DJ nights; Sony Hall tributes (The Machine, Strangelove, Kinda Kinks);
Town Hall comedy and podcasts; MSG's Z100 Jingle Ball; Brooklyn Steel's R.E.M. "Document" cover set.
- Dropped ÖOF TATATÁ (Jason Momoa's band, currently a covers set) as a cover act, Nov 30, 2026.
- Dropped the Martha & Rufus Wainwright annual holiday benefit show (benefits rule), Nov 30, 2026.
- Dropped cover acts Jerry / Jeff (Garcia/Tweedy covers) and Out of Pocket (cover band), Nov 30, 2026.

## Refresh Dec 10, 2026 (window Dec 10 – Jan 2)
Triggered by a r/NYCConcerts reader: Elsewhere's Fri Dec 11 Hall show (Mark William Lewis) was missing because
New York hadn't been re-collected since Nov 30. Window events 279 → 356; past events trimmed.
- **New venues (reader request, Dec 7 vibe check):** Bar Freda (Ridgewood; barfreda.com lists nothing, use
  Songkick 4409565 / JamBase `bar-freda`; schedule mostly via newsletter/Instagram, so coverage is thin) and
  Freddy's Bar (South Slope; freddysbar.com/events works). Gold Sounds was already in. Young Ethel's still on hold.
- **Music Hall of Williamsburg:** closed at the end of 2026 (lease not renewed; JamBase, Dec 18, 2025). Its Bowery Presents page and JamBase list nothing for 2027 (checked Dec 27, 2026). 0 shows is correct; stop looking unless a reopening is announced.
  Confirm and remove at the next refresh.
- Sources that worked this time: villagevanguard.com, bluenotejazz.com, dromnyc.com, publicrecords.nyc,
  roulette.org/calendar, barclayscenter.com/events, Kings Theatre (atgtickets), Afton Tickets for Arlene's Grocery,
  Shotgun for Nublu (only ~2 weeks ahead), mercuryeastpresents.com (Bowery Ballroom, Mercury Lounge loaded this time).
- Nublu "Nc62" events are at Nublu Classic (62 Loisaida Ave): kept named-artist ones with room "Nublu Classic".
- Dropped this pass (examples): Bill Frisell Roulette benefit; Hot 97 Winter Fest (radio festival bill); Z100 Jingle
  Ball; Spencer Zahn "Charlie Brown Christmas" set; Fab Faux (Beatles tribute); Labiahead (Radiohead tribute);
  Pup Punk (cover party); New York String Orchestra (student seminar); ÖOF TATATÁ again (cover act, Nov 30 rule).
- Joe's Pub and Bar Freda are probably under-covered (sites block fetching).
