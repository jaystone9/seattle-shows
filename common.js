// Shared helpers for 2 Week Soundcheck pages.
window.SC = (function () {
  // City editions (/seattle/, /chicago/) set these on <body>; the defaults fit pages at the site root.
  const B = document.body ? document.body.dataset : {};
  const TZ = B.tz || "America/Los_Angeles";
  const DATA = B.data || "data/seattle.json";
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const todayISO = () => new Intl.DateTimeFormat("en-CA", { timeZone: TZ }).format(new Date());
  const addDays = (iso, n) => { const d = new Date(iso + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
  const D = iso => new Date(iso + "T12:00:00Z");
  const fmt = (iso, o) => D(iso).toLocaleDateString("en-US", Object.assign({ timeZone: "UTC" }, o));
  const range = (a, b) => fmt(a, { month: "short" }) === fmt(b, { month: "short" })
    ? `${fmt(a, { month: "short", day: "numeric" })}–${fmt(b, { day: "numeric" })}`
    : `${fmt(a, { month: "short", day: "numeric" })}–${fmt(b, { month: "short", day: "numeric" })}`;
  const time = t => { if (!t) return ""; let [h, m] = t.split(":").map(Number); const ap = h >= 12 ? "pm" : "am"; h = h % 12 || 12; return m ? `${h}:${String(m).padStart(2, "0")}${ap}` : `${h}${ap}`; };
  const load = () => fetch(DATA, { cache: "no-cache" }).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });

  // Saved shows (Brian's idea, Dec 4, 2026; on trial). Kept in this browser only, per city, no accounts.
  // A show has no id, so the key is date + venue + artist. Each entry keeps a small copy of the show so
  // it can still be listed if it later drops off the listings. Past dates are dropped on load.
  const CITY = B.city || "seattle";
  const saved = (function () {
    const KEY = "sc-saved-" + CITY;
    const key = e => [e.date, e.venue, e.title].join("|");
    let m = {};
    try { m = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (x) {}
    const t0 = todayISO();
    Object.keys(m).forEach(k => { if (!m[k] || !m[k].date || m[k].date < t0) delete m[k]; });
    const put = () => { try { localStorage.setItem(KEY, JSON.stringify(m)); } catch (x) {} };
    put();
    return {
      key,
      has: e => !!m[key(e)],
      count: () => Object.keys(m).length,
      all: () => Object.keys(m).map(k => m[k]).sort((a, b) => (a.date + (a.time || "")).localeCompare(b.date + (b.time || ""))),
      toggle(e) {
        const k = key(e);
        if (m[k]) delete m[k];
        else m[k] = { date: e.date, time: e.time || null, title: e.title, support: e.support || [], venue: e.venue, url: e.url || null, link: e.link || "details" };
        put();
        return !!m[k];
      }
    };
  })();

  // One show as a calendar file (.ics), so the phone's own calendar does the reminding.
  function utcStamp(date, time) {
    const [y, mo, d] = date.split("-").map(Number), [h, mi] = time.split(":").map(Number);
    const guess = Date.UTC(y, mo - 1, d, h, mi);
    const p = {}; new Intl.DateTimeFormat("en-US", { timeZone: TZ, hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" }).formatToParts(new Date(guess)).forEach(x => p[x.type] = x.value);
    const off = Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour % 24, +p.minute) - guess;
    return new Date(guess - off);
  }
  const icsDate = dt => dt.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
  const icsText = s => String(s || "").replace(/\\/g, "\\\\").replace(/([,;])/g, "\\$1").replace(/\n/g, "\\n");
  function addToCalendar(e, venues) {
    const v = venues[e.venue] || { short: e.venue };
    let when;
    if (e.time) { const a = utcStamp(e.date, e.time); when = `DTSTART:${icsDate(a)}\r\nDTEND:${icsDate(new Date(a.getTime() + 3 * 3600e3))}`; }
    else when = `DTSTART;VALUE=DATE:${e.date.replace(/-/g, "")}\r\nDTEND;VALUE=DATE:${addDays(e.date, 1).replace(/-/g, "")}`;
    const desc = [(e.support || []).length ? "with " + e.support.join(", ") : "", e.url ? (e.link === "tickets" ? "Tickets: " : "Details: ") + e.url : "", "Found on 2 Week Soundcheck"].filter(Boolean).join("\n");
    const uid = (e.date + "-" + e.venue + "-" + e.title).replace(/[^a-z0-9]+/gi, "-").toLowerCase() + "@2weeksoundcheck.com";
    const ics = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//2 Week Soundcheck//Saved show//EN", "BEGIN:VEVENT", "UID:" + uid,
      "DTSTAMP:" + icsDate(new Date()), when, "SUMMARY:" + icsText(e.title + " at " + v.short), "LOCATION:" + icsText(v.map || v.short),
      e.url ? "URL:" + e.url : "", "DESCRIPTION:" + icsText(desc), "END:VEVENT", "END:VCALENDAR"].filter(Boolean).join("\r\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([ics], { type: "text/calendar;charset=utf-8" }));
    a.download = (e.title.replace(/[^a-z0-9]+/gi, "-").replace(/^-|-$/g, "").toLowerCase() || "show") + "-" + e.date + ".ics";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }

  // opts.save: show the save star; opts.cal: show "add to calendar" (saved list only).
  function showRow(e, venues, compact, opts) {
    opts = opts || {};
    const v = venues[e.venue] || { short: e.venue };
    const cancelled = e.status === "cancelled";
    const flag = e.status ? `<span class="flag">${esc(e.status[0].toUpperCase() + e.status.slice(1))}</span>` : "";
    // "(Matinee)", "(Early show)", "(Late show)" belong with the time, not in the artist's name.
    let title = e.title, slot = "";
    const sm = /\s*\((matinee|early show|late show|early|late)\)\s*$/i.exec(title);
    if (sm) { title = title.slice(0, sm.index); slot = " " + sm[1].toLowerCase(); }
    const t = e.time ? `<span class="t">${time(e.time)}${slot}</span> at ` : slot ? `<span class="t">${slot.trim()}</span> at ` : "";
    const btn = e.url && !cancelled ? `<a class="${e.link}" href="${esc(e.url)}" target="_blank" rel="noopener">${e.link === "tickets" ? "Tickets" : "Details"}<span class="visually-hidden"> for ${esc(title)}</span></a>` : "";
    const pv = !compact && e.preview && !cancelled ? `<button class="pv" type="button" data-track="${esc(e.preview.track)}" aria-expanded="false" aria-label="Preview ${esc(title)}: ${esc(e.preview.song || "top song")}"><svg viewBox="0 0 16 16" aria-hidden="true"><path class="i-play" d="M4 2.5v11l9-5.5z"/><rect class="i-stop" x="3.5" y="3.5" width="9" height="9" rx="1.5"/></svg><span>Hear them</span></button>` : "";
    const d = compact ? `<div class="d">${fmt(e.date, { month: "short", day: "numeric" })}<span>${fmt(e.date, { weekday: "short" })}</span></div>` : "";
    const on = opts.save && saved.has(e);
    const sv = opts.save ? `<button class="sv" type="button" data-key="${esc(saved.key(e))}" aria-pressed="${on}" title="${on ? "Saved. Tap to remove" : "Save this show"}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8l2.8 5.9 6.4.8-4.7 4.4 1.2 6.4L12 17.2l-5.7 3.1 1.2-6.4-4.7-4.4 6.4-.8z"/></svg><span class="visually-hidden">${on ? "Saved: " : "Save "}${esc(title)}</span></button>` : "";
    const cal = opts.cal && !cancelled ? `<button class="cal" type="button" data-key="${esc(saved.key(e))}">+ calendar<span class="visually-hidden"> (add to your calendar) for ${esc(title)}</span></button>` : "";
    return `<div class="show${cancelled ? " cancelled" : ""}">${d}
      <div><div class="who">${esc(title)}${flag}${e.pick ? `<span class="ep-tag">editor’s pick</span>` : ""}</div>${e.support.length ? `<div class="with">with ${esc(e.support.join(", "))}</div>` : ""}</div>
      <div class="where">${t}${v.map ? `<a class="map" href="https://www.google.com/maps/search/?api=1&amp;query=${encodeURIComponent(v.map)}" target="_blank" rel="noopener">${esc(v.short)}<span class="visually-hidden"> (map)</span></a>` : esc(v.short)}<span style="color:var(--muted)">, ${esc(v.hood || "")}</span></div>
      <div class="go">${pv}${btn}${cal}${sv}</div></div>`;
  }

  // One inline Spotify player at a time, opened under the show that asked for it.
  function previews(root) {
    root.addEventListener("click", ev => {
      const b = ev.target.closest(".pv"); if (!b) return;
      const row = b.closest(".show,.ep"), open = root.querySelector(".pv-player");
      const wasThis = open && open.previousElementSibling === row;
      if (open) { open.remove(); root.querySelectorAll('.pv[aria-expanded="true"]').forEach(x => { x.setAttribute("aria-expanded", "false"); x.querySelector("span").textContent = "Hear them"; }); }
      if (wasThis) return;
      const box = document.createElement("div");
      box.className = "pv-player";
      box.innerHTML = `<iframe title="Spotify preview" src="https://open.spotify.com/embed/track/${esc(b.dataset.track)}?utm_source=generator&theme=0" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy"></iframe>`;
      row.after(box);
      b.setAttribute("aria-expanded", "true"); b.querySelector("span").textContent = "Close";
    });
  }

  // Newsletter signup. newsletter.json can hold:
  //   form_id       beehiiv subscribe form id (loads beehiiv's form script)  <- Seattle, Chicago
  //   provider:"kit" + kit_uid + kit_src   a Kit form embed                    <- Salt Lake City
  //   embed_url     an iframe embed URL (older beehiiv embeds)
  //   subscribe_url a link to the beehiiv signup page
  // With none set, the slot says "opens soon".
  function signupHTML(nl) {
    nl = nl || {};
    if (nl.embed_url) return `<iframe class="nl-embed" title="Sign up for the Sunday email" src="${esc(nl.embed_url)}" loading="lazy" frameborder="0" scrolling="no"></iframe>`;
    if (nl.subscribe_url) return `<a class="btn" href="${esc(nl.subscribe_url)}" target="_blank" rel="noopener">Sign up for the Sunday email</a>`;
    return `<p class="nl-soon">Email signups open soon.</p>`;
  }

  // beehiiv sets a bhv_<publication>_subscribed cookie after ANY successful signup on this
  // site — and Seattle + Chicago share one publication, so that cookie can't tell the two
  // apart. We track "subscribed to THIS city" ourselves instead (this browser only), so
  // someone who's already on Seattle still sees a working Chicago form, and vice versa.
  function alreadySubscribed(nl) {
    if (!nl.form_id) return false;
    try { return !!localStorage.getItem("sc_bhv_" + nl.form_id); }
    catch (e) { return false; }
  }

  // Beehiiv's embed is a cross-origin iframe, so we can't see inside it to know a signup
  // succeeded. What we CAN see is its shared publication-wide cookie changing value. So:
  // remember whatever that cookie was when this form loaded, then watch for it to change
  // while this form is the one on screen, and attribute the change to this form_id.
  function watchForSubscribe(formId) {
    const read = () => (document.cookie.match(/bhv_[^=;]+_subscribed=([^;]*)/) || [])[1];
    const baseline = read();
    let tries = 0;
    const iv = setInterval(() => {
      tries++;
      const now = read();
      if (now && now !== baseline) {
        clearInterval(iv);
        try { localStorage.setItem("sc_bhv_" + formId, "1"); } catch (e) {}
      } else if (tries > 240) clearInterval(iv); // ~10 min, then give up quietly
    }, 2500);
    document.addEventListener("visibilitychange", () => { if (document.hidden) clearInterval(iv); }, { once: true });
  }

  // This city's signup form on its own page (beehiiv's or Kit's hosted form). Entering an email
  // there again is how a reader who never confirmed, or stopped getting the email, gets back on.
  function directSignup(nl) {
    nl = nl || {};
    if (nl.provider === "kit" && nl.kit_uid) return "https://2-week-soundcheck.kit.com/" + encodeURIComponent(nl.kit_uid);
    if (nl.form_id) return "https://subscribe-forms.beehiiv.com/v3/forms/" + encodeURIComponent(nl.form_id) + "?referrer=" + encodeURIComponent(location.origin + location.pathname);
    return nl.subscribe_url || "";
  }

  // Readers who look subscribed get a short line instead of the full form (Jay, Dec 11, 2026 —
  // replaces hiding the signup entirely, Nov 30). The signup section never disappears: someone
  // who signed up but never confirmed, signed up for a different city, or just isn't getting the
  // email always has a way to sign up again at the bottom of the page. "how" says why we think
  // they're on the list: "remembered" = this browser signed up for THIS city; "beehiiv" = beehiiv's
  // publication-wide cookie, which can't tell Seattle from Chicago, so the wording stays neutral.
  function compactSignup(slot, nl, how) {
    const box = slot.closest("#newsletter, .nl-band, .signup") || slot;
    box.classList.add("nl-compact");
    const alt = slot.nextElementSibling; if (alt && alt.classList.contains("nl-alt")) alt.remove();
    const city = (document.querySelector("#r1") || {}).textContent || "";
    const url = directSignup(nl);
    const lead = how === "remembered"
      ? `✓ This browser is already signed up${city ? " for " + esc(city) : ""}.`
      : `✓ This browser has signed up for a 2 Week Soundcheck email before.`;
    const ask = how === "remembered" ? "Not getting it?" : `Not getting ${city ? esc(city) + "’s" : "this city’s"}?`;
    slot.innerHTML = `<p class="nl-done">${lead}</p>` + (url
      ? `<a class="nl-direct" href="${esc(url)}" target="_blank" rel="noopener" data-nl-again>${ask} Sign up again →</a>`
      : "");
    track("signup-already-subscribed", { city: B.city || "seattle", how });
  }

  // Failsafe for Kit forms (Jay, Dec 27, 2026: nobody who wants to sign up may get stuck). Kit's
  // script can be blocked (ad blockers, privacy browsers), slow, or load without drawing a form. Then
  // the empty slot becomes a button to the same form on its own page plus an email address, since
  // whatever blocked the script may block that page too. If the form turns up late, it wins.
  // Shared by the city pages and the home page. "key" gets "c" (or "p") when Kit reports success.
  const HELLO = "hello@2weeksoundcheck.com";
  function mailSignup(city) {
    return `mailto:${HELLO}?subject=${encodeURIComponent("Sign me up: " + city)}&body=${encodeURIComponent("Please add me to the " + city + " Sunday email.")}`;
  }
  function kitForm(slot, o) {
    const direct = "https://2-week-soundcheck.kit.com/" + encodeURIComponent(o.uid);
    const sc = document.createElement("script");
    sc.async = true;
    sc.src = o.src;
    sc.setAttribute("data-uid", o.uid);
    slot.appendChild(sc);
    const help = document.createElement("p");
    help.className = "nl-help";
    help.innerHTML = `Trouble signing up? <a href="${esc(direct)}" target="_blank" rel="noopener" data-nl-direct>Use the form on its own page</a> or <a href="${esc(mailSignup(o.city))}" data-nl-mail>email us</a> and we'll add you.`;
    slot.after(help);
    const drawn = () => !!slot.querySelector("form.formkit-form");
    // Right after someone signs up, a way on to the shows (Jay, Dec 27, 2026): the form sits near the
    // bottom of the page, below everything worth exploring. City pages only; nobody sees it before signing up.
    let next = null;
    const seeShows = () => {
      if (next) return;
      next = document.createElement("a");
      next.className = "nl-direct nl-next"; next.href = o.shows;
      next.textContent = "See this week's shows →";
      next.addEventListener("click", () => track("signup-see-shows", { city: o.slug }));
      help.hidden = true;
      slot.after(next);
    };
    let btn = null;
    const fallback = reason => {
      if (btn || drawn()) return;
      btn = document.createElement("a");
      btn.className = "nl-direct"; btn.href = direct; btn.target = "_blank"; btn.rel = "noopener";
      btn.setAttribute("data-nl-direct", "");
      btn.textContent = `Sign up for the ${o.city} Sunday email →`;
      slot.appendChild(btn);
      track("signup-form-blocked", { city: o.slug, reason, provider: "kit" });
    };
    sc.addEventListener("error", () => fallback("script-error"), { once: true });
    setTimeout(() => fallback("timeout"), 6000);
    try {
      new MutationObserver(() => {
        if (btn && drawn()) { btn.remove(); btn = null; }
        if (o.shows && slot.querySelector(".formkit-alert-success")) seeShows();
        if (slot.querySelector(".formkit-alert-success")) { try { if (localStorage.getItem(o.key) !== "c") localStorage.setItem(o.key, o.auto ? "c" : "p"); } catch (e) {} }
      }).observe(slot, { childList: true, subtree: true });
    } catch (e) {}
    return help;
  }

  function fillSignup(slot, nl) {
    if (nl.form_id && alreadySubscribed(nl)) { compactSignup(slot, nl, "remembered"); return; }
    // Kit (kit.com) editions: Kit's script draws the form where the script tag sits.
    if (nl.provider === "kit" && nl.kit_uid) {
      // Kit uses double opt-in: the form's "success" only means "check your email", not "subscribed".
      // So a signup is remembered as "p" (pending) and the form keeps showing, with a resend hint, until
      // the reader clicks the confirm link — Kit's after-confirm redirect lands on ?nl=confirmed, which
      // NL_EARLY turns into "c". Only "c" hides the signup. (A New York reader missed the confirm email
      // and the hidden form left her no way to sign up again, Dec 6, 2026.)
      // auto_confirm (newsletter.json): Kit's confirmation email is off, so a signup is "c" right away.
      const key = "sc_kit_" + nl.kit_uid;
      let state = null;
      try { state = localStorage.getItem(key); } catch (e) {}
      if (state === "c") { compactSignup(slot, nl, "remembered"); return; }
      slot.innerHTML = "";
      const city = (document.querySelector("#r1") || {}).textContent || (nl.kit_form || "").replace(/ signup$/, "");
      kitForm(slot, { uid: nl.kit_uid, src: nl.kit_src, key, auto: nl.auto_confirm, city, slug: B.city || "seattle",
        shows: document.getElementById("picks") && B.view !== "shows" ? "#picks" : "./" });
      if (state && !(slot.nextElementSibling && slot.nextElementSibling.classList.contains("nl-alt"))) {
        const alt = document.createElement("p");
        alt.className = "nl-alt";
        alt.textContent = nl.auto_confirm   // no confirmation email in this city (New York, Dec 24, 2026): entering it again is enough
          ? "Signed up before but never got the Sunday email? Enter your email again and you're on the list."
          : "Signed up but no confirmation email? Check your spam folder, or enter your email again and we'll resend it.";
        slot.after(alt);
      }
      return;
    }
    if (nl.form_id) {
      slot.innerHTML = "";
      const sc = document.createElement("script");
      sc.async = true;
      sc.src = "https://subscribe-forms.beehiiv.com/v3/loader.js";
      sc.setAttribute("data-beehiiv-form", nl.form_id);
      slot.appendChild(sc);
      watchForSubscribe(nl.form_id);
      // Some browsers block or break the embedded form (a Chicago reader on DuckDuckGo's phone browser
      // could not type in it, Nov 17, 2026). So: always offer the same form as its own page, and if the
      // form never appears, put a plain button in its place instead of an empty box.
      const direct = "https://subscribe-forms.beehiiv.com/v3/forms/" + encodeURIComponent(nl.form_id) + "?referrer=" + encodeURIComponent(location.origin + location.pathname);
      if (!slot.nextElementSibling || !slot.nextElementSibling.classList.contains("nl-alt")) {
        const alt = document.createElement("p");
        alt.className = "nl-alt";
        alt.innerHTML = `Can't type in the box? <a href="${esc(direct)}" target="_blank" rel="noopener" data-nl-direct>Open the signup form on its own page →</a>`;
        slot.after(alt);
      }
      // Jay asked (Nov 23, 2026) why this fires as often as it does: 76 times over 3 days, 0 clicks
      // on the fallback button it shows. The 6s timer alone can't say whether beehiiv's script was
      // actually blocked (an ad/privacy blocker) or just slow to respond, so tell those apart here:
      // a script that errors is a sure block, caught right away; everything else still gets the full
      // 6s before giving up. Both get the same fallback, but now with a reason + city on the event.
      let done = false;
      const showFallback = reason => {
        if (done || slot.querySelector("iframe")) return;
        done = true;
        slot.innerHTML = `<a class="nl-direct" href="${esc(direct)}" target="_blank" rel="noopener" data-nl-direct>Sign up for the Sunday email →</a>`;
        const alt = slot.nextElementSibling; if (alt && alt.classList.contains("nl-alt")) alt.remove();
        track("signup-form-blocked", { city: B.city || "seattle", reason });
      };
      // beehiiv's loader deliberately draws no form for a visitor it knows is subscribed: it marks
      // the script data-bhv-suppressed and fires beehiiv:form-suppressed (found Nov 30, 2026 — this
      // was most of the "signup-form-blocked" events, which showed subscribers a "Sign up" link).
      // That cookie is shared by Seattle and Chicago, and is set even if the reader never confirmed,
      // so show the short "sign up again" line, never nothing (Jay, Dec 11, 2026).
      const suppressed = () => {
        if (done) return;
        done = true;
        compactSignup(slot, nl, "beehiiv");
      };
      sc.addEventListener("beehiiv:form-suppressed", suppressed, { once: true });
      slot.addEventListener("beehiiv:form-suppressed", suppressed, { once: true });
      sc.addEventListener("error", () => showFallback("script-error"), { once: true });
      setTimeout(() => sc.hasAttribute("data-bhv-suppressed") ? suppressed() : showFallback("timeout"), 6000);
    } else slot.innerHTML = signupHTML(nl);
  }

  // A signup band just above the footer on every page, plus any [data-signup] slot.
  function newsletter(data) {
    const nl = data.newsletter || {};
    const foot = document.querySelector("footer");
    // One signup per page: pages that already have a [data-signup] slot (Shows) skip the band.
    if (foot && !document.querySelector("[data-signup]") && !document.getElementById("newsletter")) {
      const band = document.createElement("section");
      band.className = "nl-band";
      band.id = "newsletter";
      band.setAttribute("aria-labelledby", "nl-h");
      band.innerHTML = `<div class="nl-copy"><h2 id="nl-h">The Sunday email</h2>
        <p>Get this week's playlist sent straight to your inbox every Sunday. Free, one email a week.</p></div>
        <div class="nl-form"><div data-signup></div><p class="nl-note"><b>Using Gmail?</b> Your first email may land in Promotions. <b>Drag it to Primary</b> so the playlist shows up in your inbox every Sunday.</p></div>`;
      foot.before(band);
    }
    // The signup is filled in after data loads, so honor a #newsletter link once it exists.
    const target = document.getElementById("newsletter");
    if (target && location.hash === "#newsletter") setTimeout(() => target.scrollIntoView(), 0);
    document.querySelectorAll("[data-signup]").forEach(s => fillSignup(s, nl));
    // Always-on, low-key way back in (Jay, Dec 6, 2026): a footer link to this city's signup form on
    // its own page, shown to everyone, subscribed or not. Entering an email there again makes Kit
    // resend a missed confirmation email, and it's how anyone stuck or unsure can sign up again.
    const again = directSignup(nl);
    document.querySelectorAll("footer [data-nl-again]").forEach(a => {
      if (!again) return;
      a.href = again;
      a.hidden = false;
      a.addEventListener("click", () => track("signup-again", { city: B.city || "seattle" }));
    });
  }

  // Tip jar (Jay, Nov 24, 2026): a small, humble donate ask, kept off the dark newsletter
  // band on purpose — it lives on paper, between that band and the footer. donate.json:
  // {enabled, url, label}. No box at all until Jay flips enabled + fills in a real url.
  function donate(data) {
    const d = data.donate;
    const navLink = document.getElementById("tip-nav");
    if (navLink) {
      if (d && d.enabled && d.url) { navLink.href = d.url; navLink.target = "_blank"; navLink.rel = "noopener"; navLink.hidden = false; }
      else navLink.hidden = true;
    }
    const foot = document.querySelector("footer");
    if (!foot || !d || !d.enabled || !d.url || document.querySelector(".tip-jar")) return;
    foot.insertAdjacentHTML("beforebegin", `<section class="tip-jar" aria-labelledby="tip-h">
      <h2 id="tip-h"><span>keep the lights on</span><svg class="scribble" viewBox="0 0 220 26" preserveAspectRatio="none" aria-hidden="true"><path d="M4 16 C 30 4, 55 24, 85 12 S 150 6, 180 15 S 210 20, 216 8"/></svg></h2>
      <p>2 Week Soundcheck is a one-person side hustle, built for the love of discovering new music and getting people out to support artists and local venues. If it's helped you find a show, a few bucks goes a long way &mdash; it keeps the lights on, and gets us closer to the next city.</p>
      <a class="tip-btn" href="${esc(d.url)}" target="_blank" rel="noopener" data-tip-jar><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/></svg>${esc(d.label || "chip in a few bucks")}</a>
      <p class="tip-note">no account, no subscription &mdash; just a one-time thanks.</p>
    </section>`);
  }

  function footer(data) {
    newsletter(data);
    donate(data);
    document.querySelectorAll("[data-cal]").forEach(a => a.href = data.calendar);
    // Google Calendar can't open webcal:// links directly; its "add by URL" screen takes the feed as cid.
    const gcal = "https://calendar.google.com/calendar/render?cid=" + encodeURIComponent(data.calendar);
    document.querySelectorAll("[data-gcal]").forEach(a => { a.href = gcal; a.target = "_blank"; a.rel = "noopener"; });
    const pl = data.playlist;
    document.querySelectorAll("[data-pl]").forEach(a => { if (pl) a.href = pl.url; else a.closest("li")?.remove(); });
    const g = new Date(data.generated), fine = document.getElementById("fine");
    if (fine) fine.textContent = `Show listings updated ${g.toLocaleDateString("en-US", { month: "long", day: "numeric" })}. Times and lineups come from each venue and can change, so check the ticket page before you go.`;
  }

  // Segmented pill switch with a sliding highlight. Call after the buttons exist and
  // whenever aria-pressed changes; it moves the .thumb under the pressed button.
  function slide(group) {
    if (!group) return;
    let t = group.querySelector(".thumb");
    if (!t) { t = document.createElement("span"); t.className = "thumb"; t.setAttribute("aria-hidden", "true"); group.prepend(t); }
    const b = group.querySelector('button[aria-pressed="true"]');
    if (!b) { t.style.opacity = 0; return; }
    t.style.opacity = 1;
    t.style.width = b.offsetWidth + "px";
    t.style.top = b.offsetTop + "px"; t.style.height = b.offsetHeight + "px"; t.style.bottom = "auto";   // rows can wrap on phones
    t.style.transform = `translateX(${b.offsetLeft - 4}px)`;
    if (!group.dataset.slideInit) { group.dataset.slideInit = 1; addEventListener("resize", () => slide(group)); document.fonts && document.fonts.ready.then(() => slide(group)); }
  }

  // City picker in the header: go to that city's version of the same page.
  function cityPicker() {
    const sel = document.getElementById("city");
    if (!sel) return;
    const page = (location.pathname.match(/(shows|playlists|contact)\.html$/) || [""])[0];
    sel.addEventListener("change", () => {
      const c = sel.value;
      location.href = `/${c}/` + page;
    });
  }
  cityPicker();

  // Page analytics (Jay, Nov 17, 2026). Off until analytics.json at the site root has a website_id.
  // Umami Cloud: no cookies, no personal data, pageviews counted by the script itself.
  // SC.track("name", {..}) records a named action; it does nothing when analytics is off.
  function track(name, props) { try { if (window.umami && window.umami.track) window.umami.track(name, props); } catch (e) {} }
  (function analytics() {
    if (/^(localhost|127\.|\[::1\])/.test(location.host) || location.protocol === "file:") return;
    fetch("/analytics.json").then(r => r.ok ? r.json() : null).then(a => {
      if (!a || !a.website_id || !a.src) return;
      const s = document.createElement("script");
      s.defer = true; s.src = a.src; s.dataset.websiteId = a.website_id;
      document.head.appendChild(s);
    }).catch(() => {});
    document.addEventListener("click", ev => {
      const t = ev.target.closest ? ev.target.closest("a,button") : null; if (!t) return;
      const city = B.city || "seattle";
      if (t.classList.contains("pv")) track(t.closest(".ep") || (t.closest(".show") && t.closest(".show").querySelector(".ep-tag")) ? "pick-hear" : "hear-them", { city });
      else if ((t.closest(".ep,.ep-side") || (t.closest(".show") && t.closest(".show").querySelector(".ep-tag"))) && t.matches(".go a.tickets")) track("pick-tickets", { city });
      else if (t.classList.contains("ep-hear")) track("pick-hear", { city });
      else if (t.matches(".go a.tickets")) track("tickets-click", { city });
      else if (t.matches(".go a.details")) track("details-click", { city });
      else if (t.matches(".where a.map")) track("map-click", { city });
      else if (t.id === "pl-transfer") track("copy-playlist", { city });
      else if (t.hasAttribute("data-nl-direct")) track("signup-direct-link", { city });
      else if (t.hasAttribute("data-nl-mail")) track("signup-by-email", { city });
      else if (t.hasAttribute("data-nl-again") && !t.closest("footer")) track("signup-again", { city, where: "band" });
      else if (t.hasAttribute("data-tip-jar")) track("tip-jar-click", { city });
      else if (t.classList.contains("nl-cta")) track("sunday-email-button", { city });
      else if (t.closest("#pl-tabs")) track("playlist-pick", { city, kind: "area" });
      else if (t.closest("#genre-chips")) track("playlist-pick", { city, kind: "genre" });
      else if (t.closest("#meter")) track("calendar-date", { city });
    });
  })();

  return { esc, todayISO, addDays, D, fmt, range, time, load, showRow, saved, addToCalendar, footer, previews, slide, track, kitForm };
})();
