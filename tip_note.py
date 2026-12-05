"""Closing tip-jar note for every city's newsletter (Jay, Dec 4, 2026).
Link comes from donate.json, the same Buy Me a Coffee link the site uses.
Wording echoes the site's tip jar. "a few good tools" is deliberate: honest that it isn't all
by hand, without making the tooling the story. Don't claim Jay finds or builds everything himself."""
import json, os

HEADING = "Keep the lights on"
BODY = ("2 Week Soundcheck is a one-person side hustle, built for the love of discovering new music "
        "and getting people out to support artists and local venues. It's just me and a few good tools, "
        "putting it together every week. If it's helped you find a show, a few bucks goes a long way. "
        "It keeps the lights on, and the dream is to make this my full-time job one day.")
NOTE = "No account, no subscription, just a one-time thanks."


def donate():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "donate.json")
    try:
        d = json.load(open(p))
    except Exception:
        return None
    return d if d.get("enabled") and d.get("url") else None


def label(d):
    return (d.get("label") or "chip in a few bucks").capitalize() + " →"
