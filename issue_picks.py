#!/usr/bin/env python3
"""Choose the featured shows for an issue's "The two weeks, by genre" section.

One shared picker for every city and both providers (beehiiv and Kit), so the rules live in one place.

Rules (Jay, Dec 20, 2026):
1. No artist appears twice in an issue. That covers an artist tagged with two genres (Post Malone
   was listed under both Hip-hop & R&B and Pop in the Salt Lake issue on Dec 20), an artist with
   two dates, and the Editor's pick (the pick is never listed again under a genre).
2. Venues are spread out when possible (Jay, Dec 20, 2026: "it should just be diversified when
   possible. If not possible, it's ok to have the same venue for 3 shows"). Within one genre a
   different venue is preferred; across the issue a venue not listed yet is preferred. A venue may
   repeat when the genre has nothing else.
Then, as before: up to 3 shows per genre, spread across the two weeks (earliest, middle, latest),
preferring shows with a "hear them" song. Genres stay in alphabetical order in the issue.

A multi-genre artist goes to the genre that has the fewest other choices, so the scarcer genre keeps
its show. If a genre has nothing left to list (its only artist is already listed elsewhere), the
issue keeps the genre heading and playlist and shows a link to the genre's shows on the site
instead of repeating the artist.

CLI, for the beehiiv drafts (which are built as TipTap JSON in the browser):
  python3 issue_picks.py --city seattle [--start 2026-12-27] [--pick "Artist Name"]
prints JSON {genre: {"shows": [...], "total": n}} in alphabetical order.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lineup import clean  # noqa: E402

PER_GENRE = 3


def artist_key(title):
    """Same artist, however the listing is dressed up: 'Zookraught (NYE)', 'Moontricks NYE', 'X (Late show)'."""
    n = clean(title)
    n = re.sub(r"\s*\([^)]*\)\s*", " ", n)
    n = re.sub(r"\s+(nye|new year'?s eve|new year'?s)$", "", n.strip(), flags=re.I)
    return re.sub(r"[^a-z0-9]+", " ", n.lower()).strip()


def _targets(n_items, k):
    if k <= 1 or n_items <= 1:
        return [0][:k]
    return [round(i * (n_items - 1) / (k - 1)) for i in range(k)]


def choose(events, genres, pick_artist=None, per=PER_GENRE):
    """events: the window's shows (not cancelled), each with title, date, venue, genres, optional preview.
    genres: the genre names that have a playlist. Returns {genre: {"shows": [event, ...], "total": n}}
    in alphabetical genre order. "total" is every show in that genre, for the "all n shows" link."""
    events = sorted(events, key=lambda e: (e["date"], e.get("time") or ""))
    by_genre = {g: [e for e in events if g in (e.get("genres") or [])] for g in genres}
    used_artists = {artist_key(pick_artist)} if pick_artist else set()
    used_venues = set()
    chosen = {}

    def pool(g):
        evs = by_genre[g]
        with_song = [e for e in evs if e.get("preview")]
        return with_song or evs

    # Scarcest genres choose first, so a two-genre artist ends up where there's least else to show.
    order = sorted((g for g in genres if by_genre[g]),
                   key=lambda g: (len({artist_key(e["title"]) for e in pool(g)} - used_artists), g))
    for g in order:
        cand = [e for e in pool(g) if artist_key(e["title"]) not in used_artists]
        # Date spread first: a venue not listed yet only wins among shows about as close to the target date.
        near = max(1, len(cand) // (per * 3))
        picks, venues_here, artists_here = [], set(), set()
        for t in _targets(len(cand), per):
            best = None
            for i, e in enumerate(cand):
                a = artist_key(e["title"])
                if a in artists_here or e in picks:
                    continue
                score = (e["venue"] in venues_here, abs(i - t) // near, e["venue"] in used_venues, abs(i - t), i)
                if best is None or score < best[0]:
                    best = (score, e)
            if best:
                e = best[1]
                picks.append(e)
                venues_here.add(e["venue"])
                artists_here.add(artist_key(e["title"]))
            if len(picks) >= per:
                break
        picks.sort(key=lambda e: (e["date"], e.get("time") or ""))
        used_artists |= artists_here
        used_venues |= venues_here
        chosen[g] = {"shows": picks, "total": len(by_genre[g])}
    return {g: chosen[g] for g in sorted(chosen)}


def check(chosen, pick_artist=None):
    """Problems with a choice (empty list = fine). check_week-style guard for the rules above."""
    probs, seen = [], {artist_key(pick_artist): "Editor's pick"} if pick_artist else {}
    for g, v in chosen.items():
        for e in v["shows"]:
            a = artist_key(e["title"])
            if a in seen:
                probs.append(f"{e['title']} listed twice ({seen[a]} and {g})")
            seen[a] = g
    return probs


def main():
    from cities import CITIES
    ap = argparse.ArgumentParser()
    ap.add_argument("--city", default="seattle")
    ap.add_argument("--start")
    ap.add_argument("--pick", help="Editor's pick artist (default: <city>/editors_pick.json if it is for --start)")
    a = ap.parse_args()
    if a.city == "seattle":
        data, cdir = "data/seattle.json", "."
    else:
        data, cdir = CITIES[a.city]["data"], CITIES[a.city]["dir"]
    d = json.load(open(data))
    start = dt.date.fromisoformat(a.start or d["playlist"]["start"])
    end = start + dt.timedelta(days=13)
    evs = [e for e in d["events"] if start.isoformat() <= e["date"] <= end.isoformat() and e.get("status") != "cancelled"]
    pick = a.pick
    if pick is None:
        try:
            pk = json.load(open(os.path.join(cdir, "editors_pick.json")))
            pick = pk.get("artist") if pk.get("start") == start.isoformat() else None
        except Exception:
            pick = None
    genres = [g["genre"] for g in d.get("genre_playlists") or [] if g.get("songs")]
    ch = choose(evs, genres, pick)
    out = {g: {"total": v["total"], "shows": [{k: e.get(k) for k in ("date", "title", "venue")} for e in v["shows"]]}
           for g, v in ch.items()}
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    print()
    for p in check(ch, pick):
        print("PROBLEM:", p, file=sys.stderr)


if __name__ == "__main__":
    main()
