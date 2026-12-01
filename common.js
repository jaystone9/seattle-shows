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

  function showRow(e, venues, compact) {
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
    return `<div class="show${cancelled ? " cancelled" : ""}">${d}
      <div><div class="who">${esc(title)}${flag}</div>${e.support.length ? `<div class="with">with ${esc(e.support.join(", "))}</div>` : ""}</div>
      <div class="where">${t}${v.map ? `<a class="map" href="https://www.google.com/maps/search/?api=1&amp;query=${encodeURIComponent(v.map)}" target="_blank" rel="noopener">${esc(v.short)}<span class="visually-hidden"> (map)</span></a>` : esc(v.short)}<span style="color:var(--muted)">, ${esc(v.hood || "")}</span></div>
      <div class="go">${pv}${btn}</div></div>`;
  }

  // One inline Spotify player at a time, opened under the show that asked for it.
  function previews(root) {
    root.addEventListener("click", ev => {
      const b = ev.target.closest(".pv"); if (!b) return;
      const row = b.closest(".show"), open = root.querySelector(".pv-player");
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

  // Readers who are already subscribed don't see the signup at all (Jay, Nov 30, 2026): the
  // whole signup section goes, along with the "Get the Sunday email" buttons that jump to it.
  function hideSignup(slot, how) {
    const box = slot.closest("#newsletter, .nl-band, .signup") || slot;
    box.hidden = true;
    box.style.display = "none";
    document.querySelectorAll('a[href="#newsletter"], a[href$="/#newsletter"]').forEach(a => {
      const li = a.closest("li");
      (li && li.children.length === 1 ? li : a).hidden = true;
      a.style.display = "none";
    });
    document.body.classList.add("nl-sub");
    track("signup-already-subscribed", { city: B.city || "seattle", how });
  }

  function fillSignup(slot, nl) {
    if (document.body.classList.contains("nl-sub")) { hideSignup(slot, "early"); return; }
    if (nl.form_id && alreadySubscribed(nl)) { hideSignup(slot, "remembered"); return; }
    // Kit (kit.com) editions: Kit's script draws the form where the script tag sits.
    if (nl.provider === "kit" && nl.kit_uid) {
      // Kit doesn't remember subscribers, so remember it here (this browser only) once the form reports success.
      const key = "sc_kit_" + nl.kit_uid;
      try { if (localStorage.getItem(key)) { hideSignup(slot, "remembered"); return; } } catch (e) {}
      slot.innerHTML = "";
      const sc = document.createElement("script");
      sc.async = true;
      sc.src = nl.kit_src;
      sc.setAttribute("data-uid", nl.kit_uid);
      slot.appendChild(sc);
      try { new MutationObserver(() => { if (slot.querySelector(".formkit-alert-success")) { try { localStorage.setItem(key, "1"); } catch (e) {} } }).observe(slot, { childList: true, subtree: true }); } catch (e) {}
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
      // Treat that as "already on the list" and hide the signup instead of falling back.
      const suppressed = () => {
        if (done) return;
        done = true;
        const alt = slot.nextElementSibling; if (alt && alt.classList.contains("nl-alt")) alt.remove();
        hideSignup(slot, "beehiiv");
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
      if (t.classList.contains("pv")) track("hear-them", { city });
      else if (t.matches(".go a.tickets")) track("tickets-click", { city });
      else if (t.matches(".go a.details")) track("details-click", { city });
      else if (t.matches(".where a.map")) track("map-click", { city });
      else if (t.id === "pl-transfer") track("copy-playlist", { city });
      else if (t.hasAttribute("data-nl-direct")) track("signup-direct-link", { city });
      else if (t.hasAttribute("data-tip-jar")) track("tip-jar-click", { city });
      else if (t.classList.contains("nl-cta")) track("sunday-email-button", { city });
      else if (t.closest("#pl-tabs")) track("playlist-pick", { city, kind: "area" });
      else if (t.closest("#genre-chips")) track("playlist-pick", { city, kind: "genre" });
      else if (t.closest("#meter")) track("calendar-date", { city });
    });
  })();

  return { esc, todayISO, addDays, D, fmt, range, time, load, showRow, footer, previews, slide, track };
})();
