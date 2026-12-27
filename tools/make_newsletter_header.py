"""Newsletter header image, one per city: city name, Jay's bandstand photo and a taped marker drawing
of the city (Jay, Dec 27, 2026: "make it more personal to the city"). Same drawings as the Instagram
signup stories. The site's own link-preview images (og-image*.jpg) are separate and unchanged.

python3 tools/make_newsletter_header.py            # writes img/newsletter/<slug>.jpg for every city below

Only needs running again if the design changes. A new city needs a drawing and a line in CITIES.
Needs Special Elite + Permanent Marker installed and google-chrome.
"""
import os, subprocess
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQ="M4,16 C60,4 110,24 170,12 S290,6 350,15 S480,20 556,8"
I="#121212";B="#1F4FD8";W="#FBFAF5"
def s(d,w=7,c=I,f="none"): return f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def win(x,y,cols,rows,dx,dy,l=12): return s("".join(f"M{x+c*dx},{y+r*dy} v{l} " for c in range(cols) for r in range(rows)),5)
water=s("M-10,462 C40,448 80,476 130,462 S220,450 270,463 S370,474 420,460 S520,450 610,464",8,B)+s("M60,492 C110,480 150,504 200,491 S300,482 350,493 S460,500 540,488",7,B)
seattle=(
 s("M270,420 C330,350 365,290 405,232 C420,212 436,222 448,214 C462,204 478,216 490,236 C530,300 565,360 625,420 Z",7,I,W)
 +s("M352,312 L380,296 L396,330 L420,290 L444,338 L468,292 L492,326 L512,290 L528,302",6)
 +s("M20,436 V330 H78 V436",7,I,W)+win(38,350,2,3,22,28)
 +s("M78,436 V372 H128 V436",7,I,W)+win(95,390,2,1,18,28)
 +s("M330,436 V356 H386 V436",7,I,W)+win(348,374,2,2,20,28)
 +s("M386,436 V392 H440 V436",7,I,W)
 +s("M470,436 L500,376 L530,436 Z M485,406 M500,436 V446",7,I,I)+s("M524,436 L548,390 L572,436 Z",7,I,I)
 +s("M176,440 C200,370 212,300 206,196 H254 C248,300 260,370 284,440 L262,440 C246,380 238,330 230,300 C222,330 214,380 198,440 Z",7,I,W)
 +s("M230,196 V300 M212,300 H248 M206,350 H254",6)
 +s("M150,160 C170,186 200,198 230,198 C260,198 290,186 310,160 Z",7,I,W)
 +s("M138,158 C170,146 290,146 322,158 C290,168 170,168 138,158 Z",7,I,I)
 +s("M176,148 C186,122 208,112 230,112 C252,112 274,122 284,148 Z",7,I,W)
 +s("M200,146 V128 M230,146 V122 M260,146 V128",5)
 +s("M218,110 L230,26 L242,110",7,I,I)
 +s("M10,438 H590",7)+water)
chicago=(
 s("M20,372 V250 H84 V372",7,I,W)+win(40,272,2,3,24,30)
 +s("M118,372 L136,150 H214 L232,372 Z",7,I,W)
 +s("M134,176 L220,232 M216,176 L130,232 M130,234 H220 M130,234 L225,300 M220,234 L125,300 M124,302 H226 M124,302 L230,366 M226,302 L120,366",5)
 +s("M156,148 V66 M194,148 V66",7)+s("M148,150 V134 H202 V150",7,I,I)
 +s("M250,372 V296 H300 V372",7,I,W)+win(267,316,2,2,18,26)
 +s("M318,372 V210 H342 V150 H362 V92 H424 V150 H444 V210 H468 V372 Z",7,I,W)
 +s("M378,90 V42 M408,90 V42",7)+s("M364,112 H422 M344,172 H442 M320,232 H466",9)
 +win(376,130,3,1,17,20)+win(358,190,5,1,17,20)+win(338,252,7,4,18,28)
 +s("M490,372 V262 L530,232 L570,262 V372",7,I,W)+win(510,284,3,3,20,28)
 # L train
 +s("M40,330 H292 Q300,330 300,340 V398 H32 V340 Q32,330 40,330 Z",7,I,W)
 +s("M308,330 H556 Q572,332 576,356 L580,398 H308 Z",7,I,W)
 +s("M34,384 H298 M310,384 H578",9,B)
 +"".join(s(f"M{x},346 h30 v22 h-30 Z",5,I,I) for x in (52,104,200,252,328,380,476))
 +s("M150,344 V396 M178,344 V396 M426,344 V396 M454,344 V396",5)+s("M528,346 H556 L562,368 H528 Z",5,I,I)
 +s("M-10,408 H610",12)+s("M-10,430 H610",6)
 +s("M80,430 V520 M300,430 V520 M520,430 V520",12)+s("M80,466 L118,432 M80,466 L42,432 M300,466 L338,432 M300,466 L262,432 M520,466 L558,432 M520,466 L482,432",7))
# suspenders under quadratic cables
def q(p0,p1,p2,n,deck):
  o=""
  for i in range(1,n):
    t=i/n;x=(1-t)**2*p0[0]+2*t*(1-t)*p1[0]+t*t*p2[0];y=(1-t)**2*p0[1]+2*t*(1-t)*p1[1]+t*t*p2[1]
    if deck-y>8:o+=f"M{x:.0f},{y:.0f} V{deck} "
  return s(o,4)
newyork=(
 s("M20,384 V262 H70 V384",7,I,W)+win(37,282,2,3,18,28)
 +s("M52,262 V244 M36,262 V244",5)+s("M28,244 V212 H60 V244 Z",6,I,I)+s("M24,212 L44,192 L64,212 Z",6,I,I)
 +s("M84,384 V236 H102 V176 H116 V138 H130 L140,104 L150,138 H164 V176 H178 V236 H196 V384 Z",7,I,W)+s("M140,102 V36",7)
 +win(118,196,3,1,22,20)+win(104,256,5,4,18,28)+win(130,154,2,1,20,20)
 +s("M212,384 V290 H262 V384",7,I,W)+win(229,310,2,2,18,28)
 +s("M500,384 V286 L560,250 V384 Z",7,I,W)+win(518,304,2,2,22,28)
 +q((-10,330),(200,360),(350,168),13,388)+q((456,168),(530,330),(640,350),8,388)
 +s("M-10,330 Q200,360 350,168 M456,168 Q530,330 640,350",7)
 +s("M340,452 V164 H466 V452 Z",7,I,W)+s("M330,164 H476 V146 H330 Z",7,I,I)
 +s("M362,384 V252 Q364,222 380,206 Q396,222 396,252 V384 Z M412,384 V252 Q412,222 428,206 Q444,222 446,252 V384 Z",6,I,"#FFE14D")
 +s("M352,186 H372 M392,184 H414 M436,188 H454 M346,414 H366 M390,424 H416 M438,412 H458",5)
 +s("M-10,390 H610",13)+s("M-10,408 H610",5)
 +water)

CITIES = {"seattle": ("Seattle", 158, seattle), "chicago": ("Chicago", 158, chicago), "new-york": ("New York", 136, newyork)}


def taped(x, y, w, h, rot, inner, border=14, tape=130):
    return f'''<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;transform:rotate({rot}deg)">
<div style="box-sizing:border-box;width:{w}px;height:{h}px;border:{border}px solid #fff;box-shadow:0 10px 28px rgba(0,0,0,.25);overflow:hidden;background:#FFE14D">{inner}</div>
<div style="position:absolute;top:-20px;left:{(w-tape)//2}px;width:{tape}px;height:38px;background:#B9B8B0;opacity:.92;transform:rotate(2deg)"></div></div>'''


def main():
    out = os.path.join(ROOT, "img", "newsletter")
    os.makedirs(out, exist_ok=True)
    for slug, (name, size, art) in CITIES.items():
        photo = f'<img src="file://{ROOT}/bandstand.jpg" style="width:100%;height:100%;object-fit:cover;display:block">'
        draw = f'<svg width="100%" height="100%" viewBox="0 0 600 505" preserveAspectRatio="xMidYMid slice" style="display:block">{art}</svg>'
        page = f'''<!doctype html><meta charset="utf-8"><body style="margin:0;width:1200px;height:630px;position:relative;overflow:hidden;background:#FBFAF5;color:#121212;font-family:'Special Elite'">
<div style="position:absolute;left:64px;top:76px;font-size:32px;letter-spacing:4px">2 WEEK SOUNDCHECK</div>
<div style="position:absolute;left:58px;top:134px;height:180px;line-height:180px;white-space:nowrap;font-family:'Permanent Marker';font-size:{size}px">{name}</div>
<svg width="535" height="34" viewBox="0 0 560 26" preserveAspectRatio="none" style="position:absolute;left:64px;top:312px"><path d="{SQ}" fill="none" stroke="#1F4FD8" stroke-width="7" stroke-linecap="round"/></svg>
<div style="position:absolute;left:64px;top:390px;font-size:40px;line-height:54px">Every concert for<br>the next two weeks.<br>Hear the artists first.</div>
{taped(858, 52, 286, 350, 4, photo)}
{taped(650, 306, 344, 292, -4, draw)}
</body>'''
        open("/tmp/_nlh.html", "w").write(page)
        subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                        "--window-size=1200,630", "--screenshot=/tmp/_nlh.png", "file:///tmp/_nlh.html"], stderr=subprocess.DEVNULL, check=True)
        Image.open("/tmp/_nlh.png").convert("RGB").save(os.path.join(out, slug + ".jpg"), quality=88)


if __name__ == "__main__":
    main()
