#!/usr/bin/env python3
"""Build a Kit newsletter issue body. Every city is on Kit since Dec 27, 2026: seattle, chicago, new-york.

Usage: python3 tools/build_kit_issue.py --city new-york [--start 2026-12-13]

Writes <city>/issues/<start>-kit.html (paste into the Kit broadcast as ONE HTML block, on the
"2 Week Soundcheck" template from tools/kit-template.html) and <city>/issues/<start>-kit.txt
(subject, preview text, audience line). Same format as the beehiiv issues since Nov 22, 2026:
one button, the smaller playlists, Editor's pick, the two weeks by genre (alphabetical), all shows,
then the reply / share / sponsor lines.

Editor's pick is Jay's each week, an ARTIST (not a song), in the compact taped format (Dec 11, 2026):
make the images with tools/make_pick.py into img/picks/<start>-<city>/ and push them, then put
<city>/editors_pick.json as
  {"start": "2026-12-13", "artist": "...", "artist_url": "https://open.spotify.com/artist/...",
   "ticket_url": "https://...", "alt": "Editor's pick: artist, bio, date, venue, openers"}
No pronouns for the artist anywhere. If the file is missing, for another week, or the old song
format, the issue carries a visible placeholder and the check line says so. Never send an issue
with the placeholder in it.
"""
import argparse
import datetime as dt
import html
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from build_site import editions  # noqa: E402  (Seattle first, then cities.py)
from issue_picks import check, choose  # noqa: E402
from tip_note import BODY as TIP_BODY, HEADING as TIP_HEADING, NOTE as TIP_NOTE, donate, label as tip_label  # noqa: E402

INK, BLUE, YELLOW, MUTED = "#121212", "#1F4FD8", "#FFE14D", "#5A6476"
MONO = "'Courier New', Courier, monospace"


def esc(s):
    return html.escape(str(s), quote=True)


def rng(s, e):
    return f"{s:%b} {s.day}–{e.day}" if s.month == e.month else f"{s:%b} {s.day}–{e:%b} {e.day}"


def day(d):
    return f"{d:%a} {d:%b} {d.day}"


def a(url, text, color=BLUE, bold=False):
    t = f"<strong>{text}</strong>" if bold else text
    return f'<a href="{esc(url)}" style="color:{color};text-decoration:underline;">{t}</a>'


def button(url, label):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" style="margin:6px 0 18px;"><tr>'
            f'<td bgcolor="{YELLOW}" style="background-color:{YELLOW};border-radius:8px;">'
            f'<a href="{esc(url)}" style="display:inline-block;padding:10px 16px;font-family:Helvetica, Arial, sans-serif;'
            f'font-size:15px;font-weight:700;color:{INK};text-decoration:none;white-space:nowrap;">{label}</a></td></tr></table>')


def heading(text, url=None, size=19):
    inner = f'<span style="background-color:{YELLOW};border-radius:4px;padding:1px 6px;">{esc(str(text).upper())}</span>'
    if url:
        inner = (f'<a href="{esc(url)}" style="color:{INK};text-decoration:none;">{inner}</a>'
                 f' <a href="{esc(url)}" style="font-size:14px;font-weight:700;color:{BLUE};text-decoration:underline;">▶ playlist</a>')
    return (f'<h3 style="font-family:Helvetica, Arial, sans-serif;font-size:{size}px;font-weight:800;line-height:1.3;'
            f'color:{INK};margin:30px 0 10px;">{inner}</h3>')


def p(body, style=""):
    return f'<p style="margin:0 0 14px;{style}">{body}</p>'


def spread(items, n=3):
    """n items spread across the window: earliest, middle, latest (date order kept)."""
    if len(items) <= n:
        return items
    idx = sorted({round(i * (len(items) - 1) / (n - 1)) for i in range(n)})
    return [items[i] for i in idx]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", required=True)
    ap.add_argument("--start")
    args = ap.parse_args()
    c = dict(editions())[args.city]
    c["dir"] = c.get("dir") or "."   # Seattle's files sit at the repo root
    slug, name = args.city, c["name"]
    d = json.load(open(c["data"]))
    pl = d["playlist"]
    start = dt.date.fromisoformat(args.start or pl["start"])
    end = start + dt.timedelta(days=13)
    if pl.get("start") != start.isoformat():
        print(f"WARNING: citywide playlist covers {pl.get('start')}, not {start}; refresh it before sending.")
    site = f"https://2weeksoundcheck.com/{slug}/"
    shows_url = site + "shows.html"
    venues = d.get("venues", {})

    evs = [e for e in d["events"] if start.isoformat() <= e["date"] <= end.isoformat() and e.get("status") != "cancelled"]
    evs.sort(key=lambda e: (e["date"], e.get("time") or ""))
    n_shows = len(evs)

    def where(e):
        v = venues.get(e["venue"], {})
        short, hood = v.get("short", e["venue"]), v.get("hood", "")
        return short if not hood or hood.lower() in short.lower() else f"{short}, {hood}"

    def show_line(e):
        q = shows_url + "?q=" + urllib.parse.quote(e["title"])
        dd = dt.date.fromisoformat(e["date"])
        return p(f"{day(dd)} · {a(q, esc(e['title']))} · {esc(where(e))}")

    h = []
    # Header: city name, the bandstand photo and a taped drawing of the city (Jay, Dec 27, 2026).
    # Made by tools/make_newsletter_header.py; a city without one yet falls back to its link-preview image.
    head = f"img/newsletter/{slug}.jpg"
    if not os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), head)):
        head = f'og-image{"" if slug == "seattle" else "-" + slug}.jpg'
    h.append(f'<a href="{esc(site)}"><img src="https://2weeksoundcheck.com/{head}" width="528" alt="2 Week Soundcheck · {esc(name)}" '
             f'style="display:block;width:100%;max-width:536px;height:auto;margin:0 0 18px;"></a>')
    h.append(f'<h1 style="font-family:Helvetica, Arial, sans-serif;font-size:30px;line-height:1.15;font-weight:800;color:{INK};margin:0 0 8px;">'
             f'{esc(name)}&#8217;s next two weeks: {n_shows} shows, a playlist for every taste</h1>')
    h.append(p(f"Hear the artists first, then pick a show. {esc(rng(start, end))}.", f"font-size:18px;font-weight:700;color:{MUTED};margin:0 0 22px;"))
    h.append(p(f"<strong>{esc(name.upper())} · {esc(rng(start, end).upper())} · {n_shows} SHOWS</strong>",
               "font-size:15px;letter-spacing:.02em;"))
    h.append(p(f"The {esc(name)} playlist has new songs today: {pl.get('songs', '?')} songs from {pl.get('artists', '?')} artists "
               f"playing in the next two weeks."))
    h.append(button(pl["url"], f"▶ Play the {esc(name)} playlist"))
    areas = d.get("area_playlists") or {}
    areas = list(areas.values()) if isinstance(areas, dict) else areas
    if areas:
        names = [ap_.get("area") or ap_["name"].split(" · ", 1)[-1].split(" — ")[0] for ap_ in areas]
        h.append(p("Or a smaller one: " + " | ".join(a(x["url"], esc(nm)) for x, nm in zip(areas, names))))
    h.append(p("Save one on Spotify, once. The link never changes; the songs do, every Sunday.", f"color:{MUTED};font-size:14px;"))

    # Editor's pick
    pick_ok = False
    try:
        pk = json.load(open(os.path.join(c["dir"], "editors_pick.json")))
        img_dir = f"img/picks/{start.isoformat()}-{slug}/"
        pick_ok = (pk.get("start") == start.isoformat() and pk.get("artist_url") and pk.get("ticket_url")
                   and os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), img_dir, "pick.jpg")))
    except Exception:
        pk = {}
    if pick_ok:
        # The block carries its own "Editor's pick · CITY" label, so no heading here.
        base = "https://2weeksoundcheck.com/" + img_dir
        q = shows_url + "?q=" + urllib.parse.quote(pk["artist"])
        h.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#FBFAF5;margin:24px 0 8px;">'
                 f'<tr><td><a href="{esc(q)}"><img src="{base}pick.jpg" width="600" alt="{esc(pk.get("alt") or pk["artist"])}" '
                 f'style="display:block;width:100%;max-width:600px;height:auto;border:0;"></a></td></tr>'
                 # The two buttons sit side by side in their own table: the Kit template makes every image
                 # display:block, which stacked them (fixed Dec 27, 2026).
                 f'<tr><td align="center" style="padding:4px 0 18px;">'
                 f'<table role="presentation" align="center" cellpadding="0" cellspacing="0" style="margin:0 auto;"><tr>'
                 f'<td style="padding:0 6px 0 0;"><a href="{esc(pk["artist_url"])}"><img src="{base}btn_spotify.png" width="178" alt="Listen to {esc(pk["artist"])} on Spotify" style="display:block;border:0;"></a></td>'
                 f'<td style="padding:0 0 0 6px;"><a href="{esc(pk["ticket_url"])}"><img src="{base}btn_tickets.png" width="117" alt="Get tickets" style="display:block;border:0;"></a></td>'
                 f'</tr></table>'
                 f'</td></tr></table>')
    else:
        h.append(heading("Editor's pick"))
        h.append(p("<strong>[EDITOR'S PICK GOES HERE — Jay's pick for this week]</strong>", "background-color:#FFD6D6;padding:6px;"))

    # The two weeks, by genre (alphabetical)
    h.append(f'<h2 style="font-family:Helvetica, Arial, sans-serif;font-size:21px;font-weight:800;text-transform:uppercase;'
             f'color:{INK};margin:34px 0 4px;text-decoration:underline;text-decoration-color:{BLUE};text-decoration-thickness:3px;">The two weeks, by genre</h2>')
    h.append(p("Every genre has its own playlist: tap ▶ playlist.", f"color:{MUTED};font-size:14px;"))
    # Featured shows come from issue_picks.choose: no artist twice in the issue (Editor's pick included),
    # no venue twice in a genre, venues spread across the issue (Jay, Dec 20, 2026).
    gpl = {g["genre"]: g for g in d.get("genre_playlists") or [] if g.get("songs")}  # empty playlists stay out
    slugs = {g["genre"]: g["slug"] for g in d.get("genres") or []}
    chosen = choose(evs, list(gpl), pk.get("artist") if pick_ok else None)
    problems = check(chosen, pk.get("artist") if pick_ok else None)
    for genre, v in chosen.items():
        h.append(heading(genre, gpl[genre].get("url")))
        for e in v["shows"]:
            h.append(show_line(e))
        n = v["total"]
        genre_url = f"{shows_url}?genre={slugs.get(genre, '')}"
        if not v["shows"]:
            h.append(p(a(genre_url, f"See the {n} {esc(genre)} show{'s' if n != 1 else ''}"), "font-size:14px;"))
        elif n > len(v["shows"]):
            h.append(p(a(genre_url, f"all {n} {esc(genre)} shows"), "font-size:14px;"))

    h.append(p(a(shows_url, f"All {n_shows} shows", bold=True), "margin-top:28px;font-size:17px;"))
    h.append(p("Which venue or neighborhood are we missing? Reply and tell us."))
    h.append(p(f"Every share really helps. Forward this to a friend, or send them {a(site, site)}"))
    h.append(p("Run a venue or local business? Sponsor an issue. Just reply to this email."))
    h.append(p(f"See you at the show,<br>2 Week Soundcheck"))
    tip = donate()
    if tip:  # tip jar goes last, at the very bottom of every issue
        h.append(heading(TIP_HEADING))
        h.append(p(TIP_BODY))
        h.append(button(tip["url"], tip_label(tip)))
        h.append(p(TIP_NOTE, f"color:{MUTED};font-size:14px;"))

    os.makedirs(os.path.join(c["dir"], "issues"), exist_ok=True)
    base = os.path.join(c["dir"], "issues", f"{start}-kit")
    open(base + ".html", "w").write("\n".join(h) + "\n")
    subject = f"{name}'s next two weeks: {n_shows} shows, a playlist for every taste"
    preview = f"Hear the artists first, then pick a show. {rng(start, end)}."
    form = (d.get("newsletter") or {}).get("kit_form") or f"{name} signup"
    open(base + ".txt", "w").write(
        f"SUBJECT: {subject}\nPREVIEW: {preview}\nSEND TO: Subscribed to → forms → {form} (only)\n"
        f"TEMPLATE: 2 Week Soundcheck (HTML)\nEDITOR'S PICK: {'ok' if pick_ok else 'MISSING — do not send'}\n"
        f"SHOWS: {n_shows}  PLAYLIST: {pl.get('songs')} songs / {pl.get('artists')} artists  {pl['url']}\n"
        f"REPEATS / VENUES: {'ok' if not problems else 'PROBLEM — ' + '; '.join(problems)}\n")
    print(base + ".html")
    print(open(base + ".txt").read())


if __name__ == "__main__":
    main()
