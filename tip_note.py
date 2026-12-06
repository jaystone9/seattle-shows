"""Closing tip-jar note for every city's newsletter (Jay, Dec 4, 2026).
Link comes from donate.json, the same Buy Me a Coffee link the site uses.
Wording echoes the site's tip jar. Jay, Dec 5: about supporting the site and keeping the lights on; no 'one person' here (the share line already says it). Don't claim Jay finds or builds everything himself by hand."""
import json, os

HEADING = "Keep the lights on"
BODY = ("If 2 Week Soundcheck has helped you find a show, a few bucks goes a long way. "
        "It supports the site and newsletter and keeps the lights on.")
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
