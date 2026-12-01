"""Search-engine layer for the built pages (added Nov 29, 2026).

Called by build_site.py on every build, so nothing here is hand-edited into the pages:
- seo_page(): a search-friendly <title> and description per city page, a canonical link,
  and (city page + All shows) schema.org MusicEvent data for the shows, so Google can list
  them in its "concerts this weekend" event results.
- write_sitemap(): robots.txt and sitemap.xml at the site root.

Wording follows the content rules: "artists" not "bands", "every concert" is fine, never
promise "updated daily" (show data is refreshed weekly).
"""
import datetime as dt
import glob
import html as H
import json
import re
from zoneinfo import ZoneInfo

SITE = "https://2weeksoundcheck.com"
BRAND = "2 Week Soundcheck"

# Short names people actually type ("salt lake city concerts", "slc concerts").
STATE = {"seattle": "WA", "chicago": "IL", "salt-lake": "UT", "new-york": "NY"}


def _texts(page, name, n_venues):
    venues = f"{n_venues} venues" if n_venues else "the city's best venues"
    return {
        "index.html": (
            f"{name} Concerts This Week & This Weekend | {BRAND}",
            f"Every concert in {name} this week and this weekend: tonight's shows, weekend picks, "
            f"ticket links and a free Spotify playlist of the artists playing, from {venues}. New every Sunday."),
        "shows.html": (
            f"All {name} Concerts, Next 2 Weeks | {BRAND}",
            f"Every {name} concert in the next two weeks, by date, venue, neighborhood and genre, "
            f"with ticket links. {venues[0].upper() + venues[1:]}, one list."),
        "playlists.html": (
            f"{name} Concert Playlists on Spotify | {BRAND}",
            f"Spotify playlists of the artists playing {name} in the next two weeks, by neighborhood "
            f"and genre. Save one and it refreshes itself every Sunday."),
        "venues.html": (
            f"{name} Music Venues | {BRAND}",
            f"The {venues} 2 Week Soundcheck follows in {name}, grouped by neighborhood, "
            f"each linking to that room's own calendar."),
        "contact.html": (
            f"Contact · {BRAND} {name}",
            f"Report a problem with a {name} listing or get in touch with {BRAND}."),
    }.get(page)


def _addr(text, city_name, slug):
    """"Venue, 123 Street, City, ST 12345" -> PostalAddress (falls back to the raw text)."""
    m = re.search(r",\s*([^,]+),\s*([^,]+),\s*([A-Z]{2})\s+(\d{5})\s*$", text or "")
    if not m:
        return {"@type": "PostalAddress", "addressLocality": city_name,
                "addressRegion": STATE.get(slug, ""), "addressCountry": "US"}
    return {"@type": "PostalAddress", "streetAddress": m.group(1).strip(), "addressLocality": m.group(2).strip(),
            "addressRegion": m.group(3), "postalCode": m.group(4)}


def _address_for(venue, addr_book):
    for k, a in addr_book.items():
        if k.lower() in venue.lower() or venue.lower() in k.lower():
            return a
    return ""


def events_ld(data, slug, city_name, tz, addr_book, days):
    """schema.org MusicEvent list for `days` days from the current playlist's Sunday."""
    # Anchored to the playlist's Sunday, not build day: Thursday prep builds the pages on a
    # branch that goes live Sunday without a rebuild.
    # Runs from today (or the playlist's Sunday, if earlier) through `days` past that Sunday, so a
    # city whose playlist starts later (New York went live Nov 30 with a Dec 6 playlist) still lists
    # this week's shows. The extra days before a Thursday-prep Sunday are past by go-live; harmless.
    now = dt.datetime.now(ZoneInfo(tz)).date()
    anchor = now
    try:
        anchor = dt.date.fromisoformat((data.get("playlist") or {})["start"])
    except Exception:
        pass
    today = min(now, anchor)
    last = (anchor + dt.timedelta(days=days - 1)).isoformat()
    page = f"{SITE}/{slug}/shows.html"
    image = f"{SITE}/og-image.jpg" if slug == "seattle" else f"{SITE}/og-image-{slug}.jpg"
    out = []
    clean = lambda t: re.sub(r"\s*\((matinee|early show|late show)\)\s*$", "", t, flags=re.I)
    for e in data.get("events", []):
        if not (today.isoformat() <= e["date"] <= last):
            continue
        start = e["date"]
        if e.get("time") and re.match(r"^\d{1,2}:\d{2}$", e["time"]):
            h, m = map(int, e["time"].split(":"))
            d = dt.datetime.combine(dt.date.fromisoformat(e["date"]), dt.time(h % 24, m), ZoneInfo(tz))
            start = d.isoformat(timespec="minutes")
        v = data.get("venues", {}).get(e["venue"], {})
        place = {"@type": "Place", "name": e["venue"],
                 "address": _addr(_address_for(e["venue"], addr_book), city_name, slug)}
        ev = {
            "@type": "MusicEvent",
            "name": f'{clean(e["title"])} at {v.get("short") or e["venue"]}',
            "startDate": start,
            "eventStatus": "https://schema.org/EventCancelled" if e.get("status") == "cancelled"
                           else "https://schema.org/EventScheduled",
            "location": place,
            "performer": [{"@type": "PerformingGroup", "name": n} for n in [clean(e["title"])] + list(e.get("support") or [])],
            "url": page,   # Google's event results link here, so searchers land on the site
            "image": image,
        }
        if e.get("link") == "tickets" and e.get("url"):
            ev["offers"] = {"@type": "Offer", "url": e["url"], "availability": "https://schema.org/InStock"}
        out.append(ev)
    return out


def seo_page(html, page, slug, c, addr_book):
    """Apply title, description, canonical and event data to one built city page."""
    name = c["name"]
    data = {}
    if glob.glob(c["data"]):
        data = json.load(open(c["data"]))
    texts = _texts(page, name, len(data.get("venues", {})))
    if not texts:
        return html
    title, desc = texts
    url = f"{SITE}/{slug}/" + ("" if page == "index.html" else page)
    html = re.sub(r"<title>.*?</title>", f"<title>{H.escape(title)}</title>", html, count=1, flags=re.S)
    html = re.sub(r'<meta name="description" content="[^"]*">',
                  f'<meta name="description" content="{H.escape(desc)}">', html, count=1)
    html = re.sub(r'\n<link rel="canonical"[^>]*>', "", html)
    html = html.replace("</title>", f'</title>\n<link rel="canonical" href="{url}">', 1)
    html = re.sub(r'\n<script type="application/ld\+json" id="seo-ld">.*?</script>', "", html, flags=re.S)
    graph = [{"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc,
              "isPartOf": {"@type": "WebSite", "name": BRAND, "url": SITE + "/"},
              "about": {"@type": "City", "name": name}}]
    if page in ("index.html", "shows.html") and data:
        # City page: this week; All shows: two weeks, from the playlist's Sunday. Kept
        # short because it is inline in the page (Chicago's two weeks is ~300 shows).
        graph += events_ld(data, slug, name, c["tz"], addr_book, 7 if page == "index.html" else 14)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    ld = ld.replace("</", "<\\/")
    html = html.replace("</body>", f'<script type="application/ld+json" id="seo-ld">{ld}</script>\n</body>', 1)
    return html


def seo_home(html, editions):
    names = [c["name"] for _, c in editions if c.get("live")]
    joined = ", ".join(names[:-1]) + " & " + names[-1] if len(names) > 1 else (names[0] if names else "")
    title = f"Concerts This Week in {joined} | {BRAND}"
    desc = (f"Every concert in {', '.join(names[:-1])} and {names[-1]} over the next two weeks: ticket links, "
            f"this weekend's shows and a free Spotify playlist of the artists playing. New every Sunday.")
    html = re.sub(r"<title>.*?</title>", f"<title>{H.escape(title)}</title>", html, count=1, flags=re.S)
    html = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{H.escape(desc)}">', html, count=1)
    html = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{H.escape(desc)}">', html, count=1)
    html = re.sub(r'\n<link rel="canonical"[^>]*>', "", html)
    html = html.replace("</title>", f'</title>\n<link rel="canonical" href="{SITE}/">', 1)
    return html


def write_sitemap(editions, pages=("index.html", "shows.html", "playlists.html", "venues.html")):
    today = dt.date.today().isoformat()
    urls = []
    for slug, c in editions:
        if not c.get("live"):
            continue
        try:
            mod = json.load(open(c["data"]))["generated"][:10]
        except Exception:
            mod = today
        for p in pages:
            pri = {"index.html": "1.0", "shows.html": "0.9"}.get(p, "0.5")
            urls.append((f"{SITE}/{slug}/" + ("" if p == "index.html" else p), mod, "weekly", pri))
    urls.insert(0, (f"{SITE}/", max((u[1] for u in urls), default=today), "weekly", "0.8"))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, mod, freq, pri in urls:
        xml.append(f"  <url><loc>{loc}</loc><lastmod>{mod}</lastmod><changefreq>{freq}</changefreq><priority>{pri}</priority></url>")
    xml.append("</urlset>\n")
    _write("sitemap.xml", "\n".join(xml))
    _write("robots.txt", f"User-agent: *\nDisallow: /tools/\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")


def _write(path, text):
    if not glob.glob(path) or open(path).read() != text:
        open(path, "w").write(text)
