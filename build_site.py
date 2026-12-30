#!/usr/bin/env python3
"""Build the 2 Week Soundcheck site data for one city edition.

Usage: python3 build_site.py [shows_dir] [playlists.json] [out.json]
       python3 build_site.py --city chicago     (another edition; see cities.py)
Defaults: shows/  playlists.json  data/seattle.json
playlists.json is a list, newest first; the first entry is "this week's".

Reads the same shows/*.json the calendar feed uses, keeps today onward
(Pacific), splits headliner from support, labels each link as a ticket page
or an info page, and adds the current playlist + newsletter settings. Every build also
regenerates each city's pages (/seattle/, /chicago/) from templates/ and the homepage
(index.html, the city chooser) from templates/home.html.
"""
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

import seo

TZ = ZoneInfo("America/Los_Angeles")

VENUES = {
    "The Sunset Tavern": {"short": "Sunset Tavern", "hood": "Ballard", "site": "https://sunsettavern.com/"},
    "Tractor Tavern": {"short": "Tractor Tavern", "hood": "Ballard", "site": "https://tractortavern.com/"},
    "Conor Byrne Pub": {"short": "Conor Byrne", "hood": "Ballard", "site": "https://www.conorbyrnepub.com/"},
    "Hidden Hall": {"short": "Hidden Hall", "hood": "Fremont", "site": "https://www.hiddenhall.com/"},
    "Nectar Lounge": {"short": "Nectar Lounge", "hood": "Fremont", "site": "https://www.nectarlounge.com/"},
    "The Crocodile": {"short": "The Crocodile", "hood": "Belltown", "site": "https://www.thecrocodile.com/"},
    "Showbox at the Market": {"short": "Showbox", "hood": "Pike Place", "site": "https://www.showboxpresents.com/"},
    "Showbox SoDo": {"short": "Showbox SoDo", "hood": "SoDo", "site": "https://www.showboxpresents.com/"},
    "Benaroya Hall": {"short": "Benaroya Hall", "hood": "Downtown", "site": "https://www.benaroyahall.org/"},
    "Dimitriou's Jazz Alley": {"short": "Jazz Alley", "hood": "Downtown", "site": "https://www.jazzalley.com/www-home/calendar.jsp"},
    "The Triple Door": {"short": "Triple Door", "hood": "Downtown", "site": "https://thetripledoor.net/mainstage-calendar"},
    "WaMu Theater": {"short": "WaMu Theater", "hood": "SoDo", "site": "https://www.wamutheater.com/"},
    "Chateau Ste. Michelle": {"short": "Ste. Michelle", "hood": "Woodinville", "site": "https://www.ste-michelle.com/visit-us/summer-concerts"},
    "Dune Peninsula": {"short": "Dune Peninsula", "hood": "Tacoma", "site": "https://www.metroparkstacoma.org/"},
    "Neumos": {"short": "Neumos", "hood": "Capitol Hill", "site": "https://www.neumos.com/"},
    "Barboza": {"short": "Barboza", "hood": "Capitol Hill", "site": "https://www.thebarboza.com/"},
    "Climate Pledge Arena": {"short": "Climate Pledge Arena", "hood": "Seattle Center", "site": "https://climatepledgearena.com/events/"},
    "T-Mobile Park": {"short": "T-Mobile Park", "hood": "SoDo", "site": "https://www.mlb.com/mariners/tickets/concerts"},
    "The Paramount Theatre": {"short": "Paramount", "hood": "Downtown", "site": "https://www.stgpresents.org/venues/paramount-theatre/"},
    "The Moore Theatre": {"short": "The Moore", "hood": "Belltown", "site": "https://www.stgpresents.org/venues/moore-theatre/"},
    "The Neptune Theatre": {"short": "The Neptune", "hood": "U District", "site": "https://www.stgpresents.org/venues/neptune-theatre/"},
    "The Vera Project": {"short": "Vera Project", "hood": "Seattle Center", "site": "https://theveraproject.org/"},
    "KEXP": {"short": "KEXP", "hood": "Seattle Center", "site": "https://www.kexp.org/events/kexp-events/"},
    "Black Lodge": {"short": "Black Lodge", "hood": "Eastlake", "site": "https://dice.fm/venue/the-black-lodge-qppa"},
    "El Corazón": {"short": "El Corazón", "hood": "Eastlake", "site": "https://www.elcorazonseattle.com/"},
    "The Funhouse": {"short": "The Funhouse", "hood": "Eastlake", "site": "https://www.elcorazonseattle.com/"},
    "Belltown Yacht Club": {"short": "Belltown Yacht Club", "hood": "Belltown", "site": "http://bycseattle.com/"},
    "Add-a-Ball": {"short": "Add-a-Ball", "hood": "Fremont", "site": "http://add-a-ball.com/"},
    "Substation": {"short": "Substation", "hood": "Fremont", "site": "https://substationseattle.com/"},
    "Baba Yaga": {"short": "Baba Yaga", "hood": "Pioneer Square", "site": "https://babayagaseattle.com/"},
    "Blue Moon Tavern": {"short": "Blue Moon Tavern", "hood": "U District", "site": "https://www.thebluemoonseattle.com/"},
    "Slim's Last Chance": {"short": "Slim's Last Chance", "hood": "Georgetown", "site": "https://www.slimslastchance.com/"},
    "The Royal Room": {"short": "Royal Room", "hood": "Columbia City", "site": "https://theroyalroomseattle.com/"},
    "Fremont Abbey Arts Center": {"short": "Fremont Abbey", "hood": "Fremont", "site": "https://www.fremontabbey.org/"},
    "Chop Suey": {"short": "Chop Suey", "hood": "Capitol Hill", "site": "https://chopsuey.com/"},
    "The Kraken Bar & Lounge": {"short": "The Kraken", "hood": "Roosevelt", "site": "https://www.songkick.com/venues/1659243-kraken-bar-and-lounge"},
    "Central Saloon": {"short": "Central Saloon", "hood": "Pioneer Square", "site": "https://centralsaloon.com/"},
    "Easy Street Records": {"short": "Easy Street", "hood": "West Seattle", "site": "https://easystreetonline.com/InStores"},
    "Clock-Out Lounge": {"short": "Clock-Out Lounge", "hood": "Beacon Hill", "site": "https://clockoutlounge.com/"},
    "Sea Monster Lounge": {"short": "Sea Monster", "hood": "Wallingford", "site": "https://www.seamonsterlounge.com/"},
    "Darrell's Tavern": {"short": "Darrell's", "hood": "Shoreline", "site": "https://darrellstavern.com/live-music-calendar/"},
    "Lucky Liquor": {"short": "Lucky Liquor", "hood": "Tukwila", "site": "https://luckyliquor.online/events"},
    "Skylark Cafe & Club": {"short": "Skylark", "hood": "West Seattle", "site": "https://www.skylarkcafe.com/calendar"},
    "Kenyon Hall": {"short": "Kenyon Hall", "hood": "West Seattle", "site": "https://www.kenyonhall.org/events"},
    "The Rabbit Box": {"short": "Rabbit Box", "hood": "Pike Place", "site": "https://www.therabbitboxseattle.com/events"},
    "Jules Maes Saloon": {"short": "Jules Maes", "hood": "Georgetown", "site": "http://julesmaes.wpengine.com/#/events"},
    "Remlinger Farms": {"short": "Remlinger Farms", "hood": "Carnation", "site": "https://www.stgpresents.org/"},
}

# Neighborhood -> area, for the area filter and area playlists. Frelard is the
# small-room heart of the project (Ballard + Fremont).
AREAS = {
    "Frelard": ["Ballard", "Fremont"],
    "Capitol Hill & Belltown": ["Capitol Hill", "Belltown", "Eastlake"],
    "Downtown, Seattle Center & SoDo": ["Downtown", "Pike Place", "Seattle Center", "SoDo", "Pioneer Square"],
    "U District & Roosevelt": ["U District", "Roosevelt", "Wallingford"],
    "South Seattle": ["Georgetown", "Columbia City", "Beacon Hill", "Tukwila"],
    "West Seattle": ["West Seattle"],
    "Out of town": ["Woodinville", "Tacoma", "Shoreline", "Carnation"],
}
# Genre playlists, in the order the chips appear. Slugs make shareable links: ?playlist=folk
# A city only shows the genres it has playlists for (Seattle added Funk & Blues on Oct 25, 2026;
# before that it was Chicago-only); a show whose genres are all outside its city's set reads "Other / Local".
GENRES = ["Pop", "Indie & Rock", "Folk & Country", "Electronic", "Hip-hop & R&B",
          "Punk & Metal", "Funk & Blues", "Jazz, World & Classical"]
GENRE_SLUGS = {"Pop": "pop", "Indie & Rock": "indie", "Folk & Country": "folk", "Electronic": "electronic",
               "Hip-hop & R&B": "hip-hop", "Punk & Metal": "punk", "Funk & Blues": "blues",
               "Jazz, World & Classical": "jazz"}

OTHER_GENRE = "Other / Local"  # in the genre window but no confirmed genre (yet)


def genre_names(title):
    """Names to look up in genres.json for a show title: the title, lineup.py's cleaned
    name, then each act of a co-bill ("A & B", "A x B", "A with B", "Fest: Headliner")."""
    from lineup import clean
    base = [title, clean(title)]
    if ": " in title:
        base.append(title.split(": ", 1)[1])
    out = []
    for n in base:
        out.append(n)
        for part in re.split(r"\s+(?:x|\+|with)\s+", n, flags=re.I):
            out.append(part)
            out += re.split(r"\s+&\s+", part)
    return [n.strip() for n in dict.fromkeys(out) if n.strip()]


def show_genres(title, confirmed):
    """Confirmed genres for a show; [] = Other / Local. The full name wins over its parts."""
    from lineup import clean
    for n in (title, clean(title)):
        if n.lower() in confirmed:
            return confirmed[n.lower()]
    found = []
    for n in genre_names(title):
        for g in confirmed.get(n.lower(), []):
            if g not in found:
                found.append(g)
    return [g for g in GENRES if g in found]


for _v in VENUES.values():
    _v["area"] = next((a for a, hoods in AREAS.items() if _v["hood"] in hoods), "Seattle")

TICKET_HOSTS = ("tixr.com", "ticketweb.com", "showboxpresents.com", "thecrocodile.com",
                "wamutheater.com", "tickpick.com", "gametime.co", "dice.fm", "axs.com",
                "ticketmaster.com", "24tix.com", "eventliveus.com", "etix.com", "seetickets", "venuepilot", "eventbrite",
                "seattlechambermusic.org", "seattlesymphony.org", "opendate", "climatepledgearena.com", "neumos.com", "thebarboza.com")

# Listing aggregators: fine as a source for the weekly collection, useless as a reader's link (no tickets,
# no venue info). A show whose only link is one of these points at the venue's own site instead (Jay, Dec 11, 2026).
AGGREGATOR_HOSTS = ("jambase.com", "songkick.com", "bandsintown.com", "concertfix.com")


def reader_url(url):
    """The url if a reader can use it, else "" (aggregator pages are dropped)."""
    host = re.sub(r"^https?://(www\.)?", "", url or "").split("/")[0].lower()
    return "" if any(host == h or host.endswith("." + h) for h in AGGREGATOR_HOSTS) else (url or "")


PRESENTER = re.compile(r"^(Showbox Presents|Hotel Crocodile Presents|Tractor Presents|KEXP Presents|KBCS Presents|Seattle Symphony)\s*:\s*", re.I)


def venue_key(ev):
    v, room = ev.get("venue", ""), ev.get("room") or ""
    if v == "The Showbox":
        return room if room in VENUES else "Showbox at the Market"
    if room == "Barboza":
        return "Barboza"
    for k in VENUES:
        if k.lower() in v.lower() or v.lower().startswith(k.lower().split(" at ")[0].lower()):
            return k
    return v


def split_title(title):
    t = title.strip()
    support = []
    m = re.search(r"\s*\(with ((?:[^()]|\([^()]*\))*)\)", t)  # allows one nested "(trio)"
    if m:
        support = [s.strip() for s in re.split(r",\s*|\s+&\s+more$", m.group(1)) if s.strip() and s.strip() not in ("& more", "Special Guests")]
        t = (t[:m.start()] + t[m.end():]).strip()
    t = PRESENTER.sub("", t)
    return t, support


CITY = None   # None = Seattle (root files); else a cities.CITIES entry


def path(name):
    """A per-city file (playlists.json, previews.json, ...): at the repo root for Seattle,
    in the city's folder otherwise. genres.json and contact.json are shared."""
    return f"{CITY['dir']}/{name}" if CITY else name


def use_city(slug):
    global CITY, VENUES, AREAS, TZ
    from cities import CITIES
    CITY = CITIES[slug]
    VENUES = {k: dict(v) for k, v in CITY["venues"].items()}
    AREAS = CITY["areas"]
    TZ = ZoneInfo(CITY["tz"])
    for v in VENUES.values():
        v["area"] = next((a for a, hoods in AREAS.items() if v["hood"] in hoods), CITY["name"])


def site_picks(events, today):
    """Editor's picks for the city page (Jay, Dec 27, 2026), from <city>/picks.json. A pick shows from
    its newsletter's Sunday ("start") until its show has passed; the page checks both dates itself, so
    nothing needs a rebuild. "also" lists any further nights. Each must match a listed show by date and artist, or the page leaves it out."""
    f = path("picks.json")
    if not glob.glob(f):
        return []
    picks = sorted((p for p in json.load(open(f)) if max([p["date"]] + p.get("also", [])) >= today.isoformat()), key=lambda p: p["date"])
    for p in picks:
        if not any(e["date"] in [p["date"]] + p.get("also", []) and e["title"] == p["artist"] for e in events):
            print(f"WARNING: Editor's pick {p['artist']} ({p['date']}) matches no listed show, so the page won't show it.")
    return picks


def main(src="shows", pl="playlists.json", out="data/seattle.json"):
    if CITY:
        src, pl, out = path("shows"), path("playlists.json"), CITY["data"]
    today = dt.datetime.now(TZ).date()
    # Keep shows from the start of the current playlist window (e.g. last Sunday), so the
    # home page chart can still show the days that have already passed, muted.
    keep_from = today
    try:
        cur = next((p for p in json.load(open(pl)) if not p.get("area") and not p.get("archive")), None)
        if cur and cur["start"] <= today.isoformat() <= cur["end"]:
            keep_from = dt.date.fromisoformat(cur["start"])
    except Exception:
        pass
    events, seen = [], set()
    for f in sorted(glob.glob(f"{src}/*.json")):
        for ev in json.load(open(f)):
            try:
                d = dt.date.fromisoformat(ev["date"])
            except Exception:
                continue
            if d < keep_from:
                continue
            key = venue_key(ev)
            title, support = split_title(ev["title"])
            k = (ev["date"], key, title.lower(), ev.get("start") or ev.get("doors") or "")
            if k in seen:
                continue
            seen.add(k)
            url = reader_url(ev.get("url"))
            host = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
            events.append({
                "date": ev["date"],
                "time": ev.get("start") or ev.get("doors"),
                "doors": ev.get("doors"),
                "title": title,
                "support": support,
                "venue": key,
                "status": (ev.get("status") or "").lower() or None,
                "url": url or VENUES.get(key, {}).get("site"),
                "link": "tickets" if any(h in host for h in TICKET_HOSTS) else "details",
            })
    events.sort(key=lambda e: (e["date"], e["time"] or "99", e["title"].lower()))
    # previews.json: {show title: {"artist": id, "track": id, "song": name}} for three weeks from the playlist's Sunday
    try:
        pv = json.load(open(path("previews.json")))
    except FileNotFoundError:
        pv = {}
    for e in events:
        p = pv.get(e["title"])
        if p and p.get("track"):
            e["preview"] = {"track": p["track"], "song": p.get("song")}
    # Genres (genres.json, confirmed each Sunday) for shows in the current playlist window only;
    # shows further out aren't reviewed yet, so they carry no "genres" key.
    try:
        confirmed = {k.lower(): v.get("genres") or [] for k, v in json.load(open("genres.json")).items()}
    except FileNotFoundError:
        confirmed = {}
    # A new edition gets genres only once its own genre playlists exist (i.e. its artists have
    # been through the Sunday genre review); before that most shows would wrongly read "Other / Local".
    try:
        if CITY and not json.load(open(path("genre_playlists.json"))):
            confirmed = {}
    except FileNotFoundError:
        confirmed = {}
    try:
        cur = next((p for p in json.load(open(pl)) if not p.get("area") and not p.get("archive")), None)
        # Three weeks from the playlist's Sunday: the page shows a rolling two weeks from today, so by
        # Saturday it reaches six days past the playlist. The weekly prep covers the same three weeks.
        # From today when the playlist starts later (New York went live mid-week, Nov 30, 2026,
        # with its Dec 6 playlists), so the days before the playlist's Sunday still get genres.
        g_from = min(cur["start"], today.isoformat())
        g_to = (dt.date.fromisoformat(cur["start"]) + dt.timedelta(days=20)).isoformat()
        if g_to < today.isoformat():
            raise ValueError
    except Exception:
        g_from, g_to = today.isoformat(), (today + dt.timedelta(days=13)).isoformat()
    # Standing genre playlists (one per genre, same Spotify playlist refreshed each Sunday).
    # They live in their own file so they never become "this week's" playlist.
    try:
        gp = {p["genre"]: p for p in json.load(open(path("genre_playlists.json"))) if p.get("id")}
    except FileNotFoundError:
        gp = {}
    city_genres = [g for g in GENRES if g in gp] or GENRES
    if confirmed:
        for e in events:
            if g_from <= e["date"] <= g_to:
                e["genres"] = [g for g in show_genres(e["title"], confirmed) if g in city_genres]
    try:
        playlists = json.load(open(pl))
    except FileNotFoundError:
        playlists = []
    # Entries with an "area" (e.g. "Frelard") are area playlists; the rest are the citywide one.
    playlist = next((p for p in playlists if not p.get("area") and not p.get("archive")), None)
    area_playlists = {}
    for p in playlists:
        if p.get("area") and p["area"] not in area_playlists:
            area_playlists[p["area"]] = p
    genre_playlists = [dict(gp[g], slug=GENRE_SLUGS[g]) for g in GENRES if g in gp]
    # No dated playlists any more (Jay, Nov 29, 2026): only the standing ones, refreshed in place.
    data = {
        "brand": "2 Week Soundcheck",
        "edition": CITY["name"] if CITY else "Seattle",
        "generated": dt.datetime.now(TZ).isoformat(timespec="minutes"),
        "calendar": f"webcal://2weeksoundcheck.com/{CITY['calendar_file'] if CITY else 'seattle-shows.ics'}",
        "newsletter": json.load(open(path("newsletter.json"))) if glob.glob(path("newsletter.json")) else {},
        "playlist": playlist,
        "playlists": playlists,
        "area_playlists": area_playlists,
        "genre_playlists": genre_playlists,
        "areas": list(AREAS),
        "genres": [{"genre": g, "slug": GENRE_SLUGS[g]} for g in city_genres] + [{"genre": OTHER_GENRE, "slug": "other"}],
        "genre_window": [g_from, g_to],
        "contact": json.load(open("contact.json")) if glob.glob("contact.json") else {},
        "donate": json.load(open("donate.json")) if glob.glob("donate.json") else {},
        # Each venue's street address, so tapping its name opens Google Maps (Jay, Nov 29, 2026).
        # Same table as the calendar feed: build_ics.ADDR for Seattle, cities.py "addr" for the rest.
        "venues": {k: dict(v, map=_venue_addr().get(k, "")) for k, v in VENUES.items()},
        "events": events,
        "picks": site_picks(events, today),
    }
    import os
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"{len(events)} upcoming events -> {out}")
    city_pages()
    stamp_assets()


def city_picker():
    """The <select id="city"> options for every page: Seattle, then each other edition,
    linked once it's live and "coming soon" (disabled) until then."""
    from cities import CITIES
    opts = [("seattle", "Seattle", False)] + [(k, c["name"] if c["live"] else f"{c['name']} (coming soon)", not c["live"])
                                              for k, c in CITIES.items() if not c.get("paused")]
    return opts


# templates/shows.html makes two pages: the city page (playlist + signup) and shows.html (the show list).
PAGES = (("index.html", "templates/shows.html"), ("shows.html", "templates/shows.html"), ("playlists.html", "templates/playlists.html"),
         ("contact.html", "templates/contact.html"), ("venues.html", "templates/venues.html"))

SEATTLE = {"name": "Seattle", "tz": "America/Los_Angeles", "data": "data/seattle.json", "area_playlists": ["Frelard", "Downtown, Seattle Center & SoDo"], "live": True}


def _venue_addr():
    """Street addresses for the city being built."""
    if CITY:
        return CITY.get("addr", {})
    from build_ics import ADDR as SEATTLE_ADDR
    return dict(SEATTLE_ADDR)


def seo_addr(slug):
    """Street addresses per edition (the calendar feed's), for the event data in seo.py."""
    if slug == "seattle":
        from build_ics import ADDR as SEATTLE_ADDR
        return dict(SEATTLE_ADDR)
    from cities import CITIES
    return CITIES[slug].get("addr", {})


def nl_attrs(slug, c):
    """data-nl-provider / data-nl-key on <body>: lets NL_EARLY know, before the page draws,
    whether this visitor is already subscribed to this city's email."""
    f = "newsletter.json" if slug == "seattle" else f"{c.get('dir', slug)}/newsletter.json"
    try:
        nl = json.load(open(f))
    except FileNotFoundError:
        return ""
    if nl.get("provider") == "kit" and nl.get("kit_uid"):
        # Cities that moved from beehiiv (Seattle, Chicago; Dec 27, 2026): a browser that signed up
        # there counts as signed up here, so NL_EARLY copies its old flag to the new key.
        old = f' data-nl-old="sc_bhv_{nl["old_beehiiv_form_id"]}"' if nl.get("old_beehiiv_form_id") else ""
        return f' data-nl-provider="kit" data-nl-key="sc_kit_{nl["kit_uid"]}"{old}'
    if nl.get("form_id"):
        return f' data-nl-provider="beehiiv" data-nl-key="sc_bhv_{nl["form_id"]}"'
    return ""


def signup_page(slug, c):
    """This city's Kit signup form on its own page. Built into every page as a plain link, so
    signing up works even if our script, our data file or Kit's embed never loads (Dec 27, 2026)."""
    f = "newsletter.json" if slug == "seattle" else f"{c.get('dir', slug)}/newsletter.json"
    try:
        nl = json.load(open(f))
    except FileNotFoundError:
        return ""
    return f'https://2-week-soundcheck.kit.com/{nl["kit_uid"]}' if nl.get("provider") == "kit" and nl.get("kit_uid") else ""


# Runs first thing in <body>, before the header is drawn: marks subscribers (the city flag
# common.js saves after a signup) so CSS hides the "Get the Sunday email" buttons from the first
# paint. beehiiv's own cookie no longer counts (Dec 11, 2026): Seattle and Chicago share it, and
# it's set before a reader confirms. The signup section itself is never hidden, only shrunk. Without it
# they flashed for a moment until beehiiv's form reported "already subscribed" (Jay, Nov 30, 2026).
# Kit cities use double opt-in, so only a confirmed reader ("c", set when Kit's after-confirm
# redirect lands here with ?nl=confirmed) is hidden; a pending signup ("p") still sees the form.
NL_EARLY = ('\n<script>(function(){try{var b=document.body,d=b.dataset,s=false,v=d.nlKey&&localStorage.getItem(d.nlKey);'
            'if(d.nlProvider==="kit"){if(d.nlKey&&/[?&]nl=confirmed\\b/.test(location.search)){localStorage.setItem(d.nlKey,"c");v="c";}'
            'if(!v&&d.nlOld&&localStorage.getItem(d.nlOld)){localStorage.setItem(d.nlKey,"c");v="c";}if(v==="c")s=true;}'
            'else if(v)s=true;'
            'if(s)b.classList.add("nl-sub");}catch(e){}})();</script>')


def editions():
    """Every city edition, Seattle first: (slug, settings)."""
    from cities import CITIES
    return [("seattle", SEATTLE)] + list(CITIES.items())


def city_pages():
    """Write /<city>/index.html, playlists.html and contact.html for every city (Seattle
    included) from templates/, rebuild the homepage (index.html, the city chooser) from
    templates/home.html and the neutral root contact.html from templates/contact.html.
    Edit the templates, never the generated pages."""
    opts = city_picker()

    def picker(html, current):
        body = "".join(f'\n        <option value="{k}"{" selected" if k == current else ""}{" disabled" if off else ""}>{label}</option>'
                       for k, label, off in opts)
        return re.sub(r'(<select id="city" aria-label="City">).*?(\s*</select>)', lambda m: m.group(1) + body + m.group(2), html, flags=re.S)

    links = "\n".join(f'      <a href="/{k}/">{e["name"]}<span>see the shows →</span></a>' for k, e in editions() if e.get("live"))
    for slug, c in editions():
        name = c["name"]
        if c.get("paused"):   # taken down for now: every page of the city is the same short note
            note = open("templates/paused.html").read().replace("<!--CITY_NAME-->", name).replace("<!--CITY_LINKS-->", links)
            os.makedirs(slug, exist_ok=True)
            for page, _ in PAGES:
                out = f"{slug}/{page}"
                if not glob.glob(out) or open(out).read() != note:
                    open(out, "w").write(note)
            continue
        for page, tpl in PAGES:
            html = open(tpl).read()
            subs = [
                ("<body>", f'<body data-city="{slug}" data-tz="{c["tz"]}" data-data="../{c["data"]}"{nl_attrs(slug, c)}>' + NL_EARLY),
                ('class="brand" href="./"', 'class="brand" href="/"'),
                ('href="site.css', 'href="../site.css'),
                ('src="common.js', 'src="../common.js'),
                ('content="https://2weeksoundcheck.com/"', f'content="https://2weeksoundcheck.com/{slug}/"'),
                ('content="https://2weeksoundcheck.com/playlists.html"', f'content="https://2weeksoundcheck.com/{slug}/playlists.html"'),
                ('content="https://2weeksoundcheck.com/contact.html"', f'content="https://2weeksoundcheck.com/{slug}/contact.html"'),
                ('content="https://2weeksoundcheck.com/venues.html"', f'content="https://2weeksoundcheck.com/{slug}/venues.html"'),
            ]
            if slug != "seattle":
                subs += [
                    ("og-image.jpg", f"og-image-{slug}.jpg"),
                    # must come before the "Seattle" swap below: the list itself contains the word Seattle
                    ('const PL_AREAS = ["Frelard", "Downtown, Seattle Center & SoDo"];', f"const PL_AREAS = {json.dumps(c['area_playlists'])};"),
                    ("Seattle", name),
                ]
            if not c.get("area_playlists"):   # no neighborhood playlists (Salt Lake): the lede names genres only
                subs.append(("with playlists by genre and neighborhood.", "with playlists by genre."))
            for a, b in subs:
                html = html.replace(a, b)
            own = signup_page(slug, c)
            if own:
                html = html.replace('<div id="signup-slot" data-signup></div>',
                                    f'<div id="signup-slot" data-signup><a class="nl-direct" href="{own}" target="_blank" rel="noopener">Sign up for the {name} Sunday email →</a></div>')
                html = html.replace('<a data-nl-again href="#" target="_blank" rel="noopener" hidden>',
                                    f'<a data-nl-again href="{own}" target="_blank" rel="noopener">')
            if page == "shows.html":
                for a, b in [('<body data-city', '<body data-view="shows" data-city'),
                             ('<a href="./" aria-current="page">Home</a>', '<a href="./">Home</a>'),
                             ('<a href="shows.html">All shows</a>', '<a href="shows.html" aria-current="page">All shows</a>'),
                             (f'<title>2 Week Soundcheck · {name}</title>', f'<title>Shows · 2 Week Soundcheck · {name}</title>'),
                             (f'content="https://2weeksoundcheck.com/{slug}/"', f'content="https://2weeksoundcheck.com/{slug}/shows.html"')]:
                    assert a in html, a
                    html = html.replace(a, b)
            if len(name) > 9:   # long names (Salt Lake City) get the smaller title size from the first paint
                html = html.replace('<span id="r1">', '<span id="r1" class="long">')
            html = picker(html, slug)   # after the name swap, so the Seattle option keeps its label
            html = seo.seo_page(html, page, slug, c, seo_addr(slug))   # titles, canonical, event data (seo.py)
            os.makedirs(slug, exist_ok=True)
            out = f"{slug}/{page}"
            if not glob.glob(out) or open(out).read() != html:
                open(out, "w").write(html)
    home_page()
    contact_root()
    not_found_page()
    seo.write_sitemap(editions())


def contact_root():
    """contact.html at the site root (the homepage's Contact link): the same forms, with no
    city picker in the header and a "Which city?" field on the report form that loads that
    city's shows. City pages link to their own /<city>/contact.html instead."""
    html = open("templates/contact.html").read()
    eds = [(k, c) for k, c in editions() if c.get("live")]
    opts = "".join(f'<option value="{k}">{c["name"]}</option>' for k, c in eds)
    cities = "".join(f'<li><a href="/{k}/">{c["name"]}</a></li>' for k, c in eds)
    html = re.sub(r'\s*<label class="edition">.*?</label>', "", html, flags=re.S)
    html = re.sub(r'<nav class="nav" aria-label="Main">.*?</nav>',
                  '<nav class="nav" aria-label="Main">\n      <a href="contact.html" aria-current="page">Contact</a>\n    </nav>', html, flags=re.S)
    html = re.sub(r'<footer>.*?</footer>',
                  '<footer>\n    <div class="foot">\n      <div>\n        <h4>About</h4>\n        <p>2 Week Soundcheck tracks every concert at a short list of rooms worth knowing, refreshed every week, so you can discover new music and go to more shows.</p>\n      </div>\n'
                  f'      <div>\n        <h4>Cities</h4>\n        <ul>{cities}</ul>\n      </div>\n    </div>\n  </footer>', html, flags=re.S)
    for a, b in [('class="nl-cta" href="#newsletter"', 'class="nl-cta" href="/#newsletter"'),
                 ('<div class="field" id="r-city-field" hidden>', '<div class="field" id="r-city-field">'),
                 ("<!--CITY_OPTIONS-->", opts),
                 ('class="brand" href="./"', 'class="brand" href="/"'),
                 ("og-image.jpg", "og-image-home.jpg"),
                 ("captioned 2 Week Soundcheck, Seattle.", "captioned 2 Week Soundcheck.")]:
        html = html.replace(a, b)
    if not glob.glob("contact.html") or open("contact.html").read() != html:
        open("contact.html", "w").write(html)


def not_found_page():
    """404.html at the site root: GitHub Pages serves it for any missing address, at any depth,
    so every link in it is absolute. One row per live city."""
    links = "\n".join(f'      <a href="/{k}/">{c["name"]}<span>see the shows →</span></a>' for k, c in editions() if c.get("live"))
    out = open("templates/404.html").read().replace("<!--CITY_LINKS-->", links)
    if not glob.glob("404.html") or open("404.html").read() != out:
        open("404.html", "w").write(out)


def home_page():
    """index.html, the city chooser: one big row per live city with this window's playlist,
    venue and artist counts (read from that city's data file; the dates appear once, under
    the rows), plus the Sunday signup with
    a city switch that loads that city's beehiiv form."""
    import html as H
    rows, forms, window = [], {}, ""
    for slug, c in editions():
        if not c.get("live") or not glob.glob(c["data"]):
            continue
        d = json.load(open(c["data"]))
        pl = d.get("playlist") or {}
        stats = ""
        if pl.get("start") and pl.get("end"):
            s0, s1 = pl["start"], pl["end"]
            a, b = dt.date.fromisoformat(s0), dt.date.fromisoformat(s1)
            window = window or (f"{a:%b} {a.day}–{b.day}" if a.month == b.month else f"{a:%b} {a.day}–{b:%b} {b.day}")
            same = lambda p: p.get("start") == s0 and p.get("end") == s1
            areas = d.get("area_playlists") or {}
            areas = areas.values() if isinstance(areas, dict) else areas
            n_pl = 1 + sum(same(p) for p in areas) + sum(same(p) for p in d.get("genre_playlists") or [])
            n_venues = len({e["venue"] for e in d.get("events", []) if max(s0, dt.date.today().isoformat()) <= e["date"] <= s1})
            parts = [(n_pl, "playlist"), (n_venues, "venue"), (pl.get("artists", 0), "artist")]
            stats = ", ".join(f"{n} {w}{'' if n == 1 else 's'}" for n, w in parts)
        rows.append((c["name"], f'      <a class="city-row" href="/{slug}/" data-city="{slug}"><span class="city-name">{H.escape(c["name"])}</span>'
                    f'<span class="city-meta">{stats}</span><span class="city-go">see the shows →</span></a>'))
        nl = d.get("newsletter") or {}
        forms[slug] = {"name": c["name"], "form_id": nl.get("form_id"), "publication_id": nl.get("publication_id"),
                       "provider": nl.get("provider"), "kit_uid": nl.get("kit_uid"), "kit_src": nl.get("kit_src"),
                       "auto_confirm": bool(nl.get("auto_confirm")), "old_form_id": nl.get("old_beehiiv_form_id")}
    tpl = open("templates/home.html").read()
    out = seo.seo_home(tpl, editions())
    out = (out.replace("<!--CITY_ROWS-->", "\n".join(r for _, r in sorted(rows)).strip())
              .replace("<!--WINDOW-->", window or "the next two weeks")
              .replace('<div id="nl-slots"></div>', '<div id="nl-slots">' + "".join(
                  f'<a class="nl-direct" href="{signup_page(k, c)}" target="_blank" rel="noopener">{H.escape(c["name"])} Sunday email →</a>'
                  for k, c in editions() if k in forms and signup_page(k, c)) + '</div>')
              .replace("/*CITY_FORMS*/{}", json.dumps(forms, ensure_ascii=False)))
    if not glob.glob("index.html") or open("index.html").read() != out:
        open("index.html", "w").write(out)


def stamp_assets(assets=("site.css", "common.js")):
    """Add ?v=<content hash> to the shared CSS/JS links so browsers fetch new copies after each change."""
    import hashlib
    import re
    pages = ["index.html", "contact.html", "404.html"] + [f"{k}/{p}" for k, _ in editions() for p, _ in PAGES]
    for page in pages:
        if not glob.glob(page):
            continue
        html = open(page).read()
        new = html
        for asset in assets:
            if not glob.glob(asset):
                continue
            v = hashlib.md5(open(asset, "rb").read()).hexdigest()[:8]
            new = re.sub(r'(["\'])((?:\.\./|/)?)' + re.escape(asset) + r'(\?v=[0-9a-f]+)?(["\'])', r"\g<1>\g<2>" + asset + "?v=" + v + r"\g<4>", new)
        if new != html:
            open(page, "w").write(new)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--city" in args:
        i = args.index("--city")
        use_city(args[i + 1])
        del args[i:i + 2]
    main(*args)
