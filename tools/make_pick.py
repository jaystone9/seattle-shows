"""Editor's pick block for the newsletter: compact, taped photo on the left, details on the right.
Gmail drops web fonts, so the on-theme part is an image made in the site's real fonts.

Usage:
python3 tools/make_pick.py --city SEATTLE --artist "Star Anna" \
  --bio "One or two sentences." --day "Fri Dec 18" --where "Tractor Tavern, Ballard" \
  [--with "Widower + Sister Swimmer"] [--photo photo.jpg] --out img/picks/2026-12-13-seattle \
  --date 2026-12-18 --spotify <artist page> --tickets <ticket page>

Writes pick.jpg (600 wide, 2x; height grows with the bio), btn_spotify.png, btn_tickets.png.
Served at https://2weeksoundcheck.com/img/picks/<start>-<city>/... once pushed.
In the email: pick.jpg full width, then the two buttons in one row under the text column
(left padding 236px), Spotify button -> the artist's Spotify page, tickets -> the show's ticket page.

With --date, --spotify and --tickets it also puts the pick on the city page (Jay, Dec 27, 2026): saves a
square photo.jpg and adds the pick to <city>/picks.json, read from the --out folder name. More nights: add "also": ["YYYY-MM-DD"] to the entry by hand. The page shows
it from that Sunday until the show has passed. --artist must be the title in the listings. Then run
build_site.py for the city.

Brand standard: every wrapped line is balanced (text-wrap: balance), never one word alone on a line.
Copy: no pronouns for the artist anywhere (bio, buttons, emails); use the name instead.
Photo: only one Jay supplies, cropped so no album-title text shows; kept in color.
No photo: the yellow "2" badge is the taped print.
Text is sized to stay readable on a phone, where the 600px block shows at about 60%.
Needs Special Elite and Permanent Marker installed (google/fonts apache/specialelite, apache/permanentmarker).
"""
import argparse, base64, html, os, subprocess
from PIL import Image

ap = argparse.ArgumentParser()
for k in ("city", "artist", "bio", "day", "where", "out"):
    ap.add_argument("--" + k, required=True)
ap.add_argument("--with", dest="support", default="")
ap.add_argument("--photo")
for k in ("date", "spotify", "tickets"):
    ap.add_argument("--" + k)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
e = html.escape
SQ = "M4,16 C60,4 110,24 170,12 S290,6 350,15 S480,20 556,8"
BG = (251, 250, 245)
name_size = 50 if len(a.artist) <= 11 else (40 if len(a.artist) <= 16 else 32)

if a.photo:
    mime = "png" if a.photo.lower().endswith(".png") else "jpeg"
    b64 = base64.b64encode(open(a.photo, "rb").read()).decode()
    inner = f'<img src="data:image/{mime};base64,{b64}" style="width:100%;height:100%;object-fit:cover">'
else:
    inner = ('<div style="width:100%;height:100%;background:#FFE14D;display:flex;flex-direction:column;align-items:center;justify-content:center">'
             '<b style="font-family:\'Permanent Marker\';font-weight:400;font-size:110px;line-height:.9">2</b>'
             f'<svg width="100" height="10" viewBox="0 0 560 26"><path d="{SQ}" fill="none" stroke="#1F4FD8" stroke-width="10" stroke-linecap="round"/></svg></div>')


def shot(name, body, w, h):
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>*{{box-sizing:border-box;margin:0}}
body{{width:{w}px;height:{h}px;background:#FBFAF5;color:#121212;font-family:'Special Elite';overflow:hidden}}
*{{text-wrap:balance}}</style></head><body>{body}</body></html>"""
    open("/tmp/_pick.html", "w").write(page)
    path = os.path.abspath(os.path.join(a.out, name))
    subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=2", f"--window-size={w},{h}", f"--screenshot={path}",
                    "file:///tmp/_pick.html"], stderr=subprocess.DEVNULL, check=True)
    return path


# Date, venue and openers each get their own line; venue never wraps, it shrinks instead.
where_size = 18 if len(a.where) <= 27 else (16 if len(a.where) <= 31 else 14)
with_size = 18 if len(a.support) <= 25 else (16 if len(a.support) <= 30 else 14)
support = f'<div style="font-size:{with_size}px;line-height:1.4;margin-top:4px">with {e(a.support)}</div>' if a.support else ""
png = shot("pick.png", f"""<div style="position:relative;width:600px;padding:28px 22px 16px 236px;min-height:250px">
 <div style="position:absolute;top:34px;left:28px;width:178px;transform:rotate(-3deg)">
  <div style="width:80px;height:22px;background:#B9B8B0;opacity:.88;margin:0 auto -11px;position:relative;z-index:1;transform:rotate(2deg)"></div>
  <div style="width:178px;height:178px;border:8px solid #fff;box-shadow:0 6px 16px rgba(0,0,0,.2)">{inner}</div></div>
 <span style="display:inline-block;background:#FFE14D;padding:4px 10px;font-size:15px;letter-spacing:2px">EDITOR'S PICK · {e(a.city)}</span>
 <div style="font-family:'Permanent Marker';font-size:{name_size}px;line-height:1;margin-top:12px">{e(a.artist)}</div>
 <svg width="220" height="12" viewBox="0 0 560 26" style="display:block;margin-top:6px"><path d="{SQ}" fill="none" stroke="#1F4FD8" stroke-width="7" stroke-linecap="round"/></svg>
 <div style="font-size:19px;line-height:1.4;margin-top:10px">{e(a.bio)}</div>
 <div style="font-size:18px;line-height:1.4;margin-top:12px"><span style="background:#FFE14D;padding:1px 6px">{e(a.day)}</span></div>
 <div style="font-size:{where_size}px;line-height:1.4;margin-top:4px;white-space:nowrap">{e(a.where)}</div>
 {support}
</div>""", 600, 900)

# Trim the unused page below the content, keep a little breathing room.
im = Image.open(png).convert("RGB")
w, h = im.size
px = im.load()
bottom = h - 1
while bottom > 0 and all(abs(px[x, bottom][i] - BG[i]) < 6 for x in range(0, w, 4) for i in range(3)):
    bottom -= 1
im.crop((0, 0, w, min(h, bottom + 28))).save(os.path.join(a.out, "pick.jpg"), quality=85)
os.remove(png)


def btn(name, label, bg, fg, w):
    shot(name, f'<div style="width:{w}px;height:46px;background:{bg};color:{fg};display:flex;align-items:center;'
               f'justify-content:center;font-size:18px;border:2px solid #121212">{e(label)}</div>', w, 46)


btn("btn_spotify.png", "Listen on Spotify", "#1F4FD8", "#FFFFFF", 196)
btn("btn_tickets.png", "Get tickets", "#FFE14D", "#121212", 130)

# The city page: square photo + an entry in <city>/picks.json (the page handles the dates itself).
if a.date and a.spotify and a.tickets:
    import json
    folder = os.path.basename(os.path.normpath(a.out))
    start, slug = folder[:10], folder[11:]
    im = Image.open(a.photo or "logo.png").convert("RGB")
    s = min(im.size)
    x, y = (im.width - s) // 2, (im.height - s) // 2
    im.crop((x, y, x + s, y + s)).resize((400, 400), Image.LANCZOS).save(os.path.join(a.out, "photo.jpg"), quality=88)
    f = "picks.json" if slug == "seattle" else f"{slug}/picks.json"
    picks = [p for p in (json.load(open(f)) if os.path.exists(f) else []) if p["start"] != start]
    picks.append({"start": start, "date": a.date, "artist": a.artist, "bio": a.bio,
                  "support": [x.strip() for x in a.support.split(" + ") if x.strip()],
                  "photo": f"/img/picks/{folder}/photo.jpg", "artist_url": a.spotify, "ticket_url": a.tickets})
    json.dump(sorted(picks, key=lambda p: p["start"]), open(f, "w"), ensure_ascii=False, indent=1)
    print(f"{a.artist} is in {f}: on the {slug} page from {start} until {a.date}.")
else:
    print("NOT on the city page: pass --date, --spotify and --tickets to add it.")
