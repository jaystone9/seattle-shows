"""Editor's pick share graphic for the artist's team, in the compact-pick look (artist, not a song).
Writes a 1080x1350 feed post and a 1080x1920 story.

python3 tools/make_share.py --city "SALT LAKE CITY" --slug salt-lake --artist "Milk & Bone" \
  --day "Wed Dec 16" --where "Kilby Court, Granary District" [--with "Girl From The Interstate"] \
  [--photo crop.jpg] --out share/

Photo: only one Jay supplies, in color, no album-title text. No photo: the yellow "2" badge.
Line breaks are balanced (text-wrap: balance): a name that wraps splits evenly, e.g. "Delvon Lamarr / Organ Trio", never one word alone on a line.
Story (Jay, Dec 27, 2026): the taped city drawing overlaps the photo's bottom corner, and a box in the space
under the show details holds the site address, sized for an Instagram link sticker to go on top.
A city without a drawing in make_newsletter_header.py gets the centered photo only. The post is unchanged.
No pronouns for the artist. Needs Special Elite + Permanent Marker installed.
"""
import argparse, base64, html, os, subprocess

from make_newsletter_header import CITIES, taped

ap = argparse.ArgumentParser()
for k in ("city", "slug", "artist", "day", "where", "out"):
    ap.add_argument("--" + k, required=True)
ap.add_argument("--with", dest="support", default="")
ap.add_argument("--photo")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
e = html.escape
SQ = "M4,16 C60,4 110,24 170,12 S290,6 350,15 S480,20 556,8"

if a.photo:
    mime = "png" if a.photo.lower().endswith(".png") else "jpeg"
    b64 = base64.b64encode(open(a.photo, "rb").read()).decode()
    inner = f'<img src="data:image/{mime};base64,{b64}" style="width:100%;height:100%;object-fit:cover">'
else:
    inner = ('<div style="width:100%;height:100%;background:#FFE14D;display:flex;flex-direction:column;align-items:center;justify-content:center">'
             '<b style="font-family:\'Permanent Marker\';font-weight:400;font-size:300px;line-height:.9">2</b></div>')


def render(name, w, h, photo, top, name_top):
    n = len(a.artist)
    size = 150 if n <= 11 else (120 if n <= 16 else 92)
    sup = f'<div style="font-size:40px;margin-top:10px">with {e(a.support)}</div>' if a.support else ""
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>*{{box-sizing:border-box;margin:0}}
body{{width:{w}px;height:{h}px;background:#FBFAF5;color:#121212;font-family:'Special Elite';position:relative;overflow:hidden}}
*{{text-wrap:balance}}</style></head><body>
<div style="position:absolute;top:{top}px;left:0;right:0;text-align:center;font-size:38px;letter-spacing:4px">2 WEEK SOUNDCHECK</div>
<div style="position:absolute;top:{top+70}px;left:0;right:0;text-align:center"><span style="display:inline-block;background:#FFE14D;padding:8px 22px;font-size:44px;letter-spacing:4px;transform:rotate(-1.5deg)">EDITOR'S PICK · {e(a.city)}</span></div>
<div style="position:absolute;top:{top+190}px;left:50%;margin-left:-{photo//2}px;width:{photo}px;transform:rotate(-3deg)">
 <div style="width:{int(photo*.4)}px;height:60px;background:#B9B8B0;opacity:.9;margin:0 auto -30px;position:relative;z-index:1;transform:rotate(2deg)"></div>
 <div style="width:{photo}px;height:{photo}px;border:20px solid #fff;box-shadow:0 14px 40px rgba(0,0,0,.25)">{inner}</div></div>
<div style="position:absolute;top:{name_top}px;left:30px;right:30px;text-align:center">
 <div style="font-family:'Permanent Marker';font-size:{size}px;line-height:1">{e(a.artist)}</div>
 <svg width="560" height="30" viewBox="0 0 560 26" style="display:block;margin:14px auto 0"><path d="{SQ}" fill="none" stroke="#1F4FD8" stroke-width="6" stroke-linecap="round"/></svg>
 <div style="margin-top:26px"><span style="background:#FFE14D;padding:2px 14px;font-size:46px">{e(a.day)}</span></div>
 <div style="font-size:42px;margin-top:16px;white-space:nowrap">{e(a.where)}</div>
 {sup}
</div>
<div style="position:absolute;bottom:0;left:0;right:0;height:90px;background:#FFE14D;display:flex;align-items:center;justify-content:center;font-size:36px;letter-spacing:1px">2weeksoundcheck.com/{e(a.slug)}</div>
</body></html>"""
    open("/tmp/_share.html", "w").write(page)
    subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    f"--window-size={w},{h}", f"--screenshot={os.path.abspath(os.path.join(a.out, name))}",
                    "file:///tmp/_share.html"], stderr=subprocess.DEVNULL, check=True)


render("share-post.png", 1080, 1350, 500, 56, 840)


def story(name):
    n = len(a.artist)
    size = 120 if n <= 16 else (92 if n <= 20 else 76)
    city = a.city.title()
    art = CITIES.get(a.slug)
    sup = f'<div style="font-size:40px;margin-top:8px">with {e(a.support)}</div>' if a.support else ""
    drawing = taped(672, 792, 330, 280, 5, '<svg width="100%" height="100%" viewBox="0 0 600 505" preserveAspectRatio="xMidYMid slice" '
                    f'style="display:block">{art[2]}</svg>', border=14, tape=120) if art else ""
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1920px;background:#FBFAF5;color:#121212;font-family:'Special Elite';position:relative;overflow:hidden}}
*{{text-wrap:balance}}</style></head><body>
<div style="position:absolute;top:170px;left:0;right:0;text-align:center;font-size:38px;letter-spacing:4px">2 WEEK SOUNDCHECK</div>
<div style="position:absolute;top:236px;left:0;right:0;text-align:center"><span style="display:inline-block;background:#FFE14D;padding:8px 22px;font-size:44px;letter-spacing:4px;transform:rotate(-1.5deg)">EDITOR'S PICK · {e(a.city)}</span></div>
<div style="position:absolute;top:350px;left:{150 if art else 230}px;width:620px;transform:rotate(-3deg)">
 <div style="width:240px;height:58px;background:#B9B8B0;opacity:.9;margin:0 auto -29px;position:relative;z-index:1;transform:rotate(2deg)"></div>
 <div style="width:620px;height:620px;border:20px solid #fff;box-shadow:0 14px 40px rgba(0,0,0,.25)">{inner}</div></div>
{drawing}
<div style="position:absolute;top:1090px;left:30px;right:30px;text-align:center">
 <div style="font-family:'Permanent Marker';font-size:{size}px;line-height:1">{e(a.artist)}</div>
 <svg width="560" height="30" viewBox="0 0 560 26" style="display:block;margin:12px auto 0"><path d="{SQ}" fill="none" stroke="#1F4FD8" stroke-width="6" stroke-linecap="round"/></svg>
 <div style="margin-top:22px"><span style="background:#FFE14D;padding:2px 14px;font-size:46px">{e(a.day)}</span></div>
 <div style="font-size:42px;margin-top:14px;white-space:nowrap">{e(a.where)}</div>
 {sup}
</div>
<div style="position:absolute;top:1500px;left:170px;width:740px;height:150px;background:#fff;border:5px solid #121212;border-radius:26px;box-shadow:9px 9px 0 #1F4FD8;display:flex;align-items:center;justify-content:center;font-size:38px;letter-spacing:.5px">2weeksoundcheck.com/{e(a.slug)}</div>
<div style="position:absolute;bottom:0;left:0;right:0;height:90px;background:#FFE14D;display:flex;align-items:center;justify-content:center;font-size:33px;padding-top:6px">Every concert in {e(city)}, the next two weeks</div>
</body></html>"""
    open("/tmp/_share.html", "w").write(page)
    subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--window-size=1080,1920", f"--screenshot={os.path.abspath(os.path.join(a.out, name))}",
                    "file:///tmp/_share.html"], stderr=subprocess.DEVNULL, check=True)


story("share-story.png")
