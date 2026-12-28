# Sunday run (2 Week Soundcheck · Seattle + Chicago + New York)

> **All three cities are on Kit (Jay, Sun Dec 27, 2026).** Seattle and Chicago moved from beehiiv: their signup forms, reader
> lists and issues are in Kit with New York's, sent from hello@2weeksoundcheck.com. This replaces every beehiiv instruction below.
> - Build each issue with `python3 tools/build_kit_issue.py --city seattle|chicago|new-york`.
> - The header is `img/newsletter/<city>.jpg` (city name, bandstand photo, taped city drawing; Jay, Dec 27, 2026). The builder adds it by itself.
> - Send each to its own form only: Subscribed to -> forms -> "Seattle signup" / "Chicago signup" / "New York signup". Never all subscribers.
> - Only for Sun Jan 3, 2027: after the Kit issues go out, one short "new address" note goes to Seattle and Chicago from beehiiv.
>   After that beehiiv sends nothing; it is kept only as a backup.
> - Before and after that send, copy anyone new from beehiiv into Kit and take anyone who unsubscribed there off Kit.
> - After any change to signup code: `python3 -m http.server 8123 &` then `node tools/test_signups.js` must print ALL PASS.

> **Salt Lake City is PAUSED (Jay, Dec 20, 2026), after its Dec 20 send.** Leave it out of every weekly step:
> no venue refresh, no `build_ics.py`/`build_site.py --city salt-lake` in the routine, no Spotify playlist refresh,
> no Kit draft, no send, no `--mark sent:salt-lake`. `check_week.py` no longer expects it. Its /salt-lake/ pages are a
> "paused" note (`templates/paused.html`); its data, venue files, Kit list and playlists are kept for a relaunch
> (steps in the `salt-lake` entry of `cities.py`). The Salt Lake section below is kept for that relaunch.

> **Close-out rule (Jay, Nov 17, 2026): a week is not finished until `python3 check_week.py` passes.**
> On Sunday Nov 15, 2026 nobody ran the Sunday steps: the site kept the Nov 8–21 playlists until Tuesday,
> the standing genre playlists kept last week's songs, and neither beehiiv issue was sent. Nothing flagged it.
> So, every week:
> 1. **Thursday prep** puts the new window on a branch named `prep/<Sunday's date>` (playlists, genre playlists,
>    issues, logs) and leaves `main` on the current week. Always push that branch.
> 2. **Sunday go-live** (scheduled task "Soundcheck Sunday go-live", early Sunday, no laptop needed) merges
>    `prep/<this Sunday>` into `main`: keep main's `previews.json` (all cities), `genres.json`, templates, CSS and JS
>    when they are supersets (check, don't assume); take the branch's playlists, genre playlists, issues,
>    genre notes and log lines; rebuild every live city and its `.ics` file (not Salt Lake while paused); push.
> 3. **All 32 standing playlists** (city, neighborhoods and genres; see the notes at the top of PLAYLIST.md)
>    are refreshed in place on Sunday in the builder page (needs Jay's laptop), then `python3 check_week.py --mark genres`.
> 4. **Sends happen only on Jay's OK in chat.** After each send: `python3 check_week.py --mark sent:<city>`
>    (`seattle`, `chicago`, `new-york`) and a "(send)" line in that city's log. If Jay decides not to send:
>    `--mark skipped:<city> "reason"`.
> 5. Finish every Sunday session by running `python3 check_week.py`, committing `weekly_status.json`, and telling
>    Jay exactly which lines are still open. A scheduled Sunday-evening check runs the same script and alerts him.

> **Editor's pick on the city page (Jay, Dec 27, 2026).** Each pick also shows on the city page from its Sunday until its show has passed; the page handles the dates. Run `tools/make_pick.py` with `--date --spotify --tickets` to save the square photo and add it to `<city>/picks.json`, then run `build_site.py` for the city. `check_week.py` fails if this week's pick is missing. Wide screens: beside the city name, above the player. a tagged row on its date too. Phones: taped into its own day. All shows: the same yellow tag on its row.
>
> **Newsletter: no repeats, varied venues (Jay, Dec 20, 2026).** No artist appears twice in an issue (two-genre artists go under one genre; the Editor's pick is never listed again under a genre); venues varied when possible (a different venue within a genre first, then venues not yet listed in the issue); the same venue for all 3 is fine when a genre has nothing else (Jay, Dec 20). `issue_picks.py` chooses the featured shows for every city (`tools/build_kit_issue.py` uses it; for beehiiv run `python3 issue_picks.py --city <city> --start <Sunday> --pick "<pick artist>"`). After adding an Editor's pick to a draft, re-run it with `--pick` and swap any rows that changed.

> **Three weeks of previews and genres (Jay, Nov 13, 2026).** The site now shows a rolling two weeks from *today*, not from Sunday, so by Saturday it reaches six days past the playlist. Playlists are still built for two weeks (Sunday → Sunday + 13). But `previews.json` (the "hear them" buttons) and the genre confirmations in `genres.json` must cover **three weeks** (Sunday → Sunday + 20) for every city. List those acts with `python3 lineup.py --days 21 --start <Sunday>` (add `--city …`). `build_site.py` tags genres for the same three weeks.


Jay starts this in the "Seattle concerts" project on Sundays when he's at his computer
("run my Sunday Soundcheck" or "run my Seattle Shows playlist"). It replaces the old
Monday scheduled task, which is paused because unattended runs can't reach the venue sites.
Needs: the Claude desktop app open and in front (about 45–60 minutes). The app's built-in
browser pane is signed in to Spotify, app.beehiiv.com and the hello@ webmail (since Oct 25, 2026),
so do beehiiv and webmail work there; the Chrome extension (Jay's personal Chrome profile) is a fallback
only, it disconnects often. The workspace's WebFetch only reaches URLs that a WebSearch surfaced,
so venue pages are read in the browser pane, not fetched.

Identity: commit as `Jayst0ne <jaystone9@users.noreply.github.com>`. Never put Jay's real
name or any personal email address in this public repo, the site, or the newsletter.

## Two cities, one newsletter (Jay, Oct 19, 2026)
Seattle and Chicago share ONE beehiiv publication, "2 Week Soundcheck". Readers are split by
which signup form they used: segment **"Seattle readers"** (the Seattle form, plus everyone who
signed up before Chicago) and segment **"Chicago readers"** (the Chicago form on /chicago/).
Each city gets its own issue, sent ONLY to its segment. Never send to All subscribers.
Segments refresh once a day, so recalculate both before sending: Audience > Segments, the row's
"..." menu > **Recalculate**.
**beehiiv limit (found Oct 25, 2026): the plan allows 1 post per 12 hours.** A lift was requested
from support@beehiiv.com (sent from hello@). Until it's lifted, send Chicago Sunday morning and
Seattle Sunday evening (12+ hours apart), or the second publish fails at the last click.
Chicago follows the same steps as Seattle with `--city chicago` (see `chicago/REFRESH.md`).
Chicago has a citywide playlist, two neighborhood playlists (Wicker Park & Logan Square and West Loop &
Pilsen, headliners + openers, like Frelard), a North Suburbs playlist (Jay's dad asked for it; the
issue says so) and 8 genre playlists named `Chicago · <Genre> — 2 Week Soundcheck`, listed in `chicago/genre_playlists.json`.
`genres.json` is shared by both cities.

**Salt Lake City (added Nov 10, 2026; PAUSED Dec 20, 2026, skip this paragraph until it relaunches).** Same steps with `--city salt-lake`
(see `salt-lake/REFRESH.md`, 11 venue files in `salt-lake/shows/`): refresh, `python3 build_ics.py
salt-lake/shows salt-lake-shows.ics --city salt-lake`, `python3 build_site.py --city salt-lake`, the standing citywide
playlist `Salt Lake City — 2 Week Soundcheck` (3 songs per headliner, its `salt-lake/playlists.json` entry
updated in place, rewrite `salt-lake/previews.json`), then the 8 standing genre playlists
`Salt Lake City · <Genre> — 2 Week Soundcheck` in `salt-lake/genre_playlists.json`. **Salt Lake genre playlists take 5 songs per headliner**
(Jay, Nov 10, 2026: the city has about 60 headliners per window, so 3 each left most genres under 20 songs);
the citywide playlist stays at 3. No neighborhood playlists yet.
Its newsletter is NOT in beehiiv: it is a Kit broadcast (kit.com, login hello@), sent on **Sunday** with the other cities (Jay, Nov 10, 2026; Monday was only needed for beehiiv's post limit), to the
filter "Subscribed to → forms → Salt Lake signup" only. Prep leaves it as a Kit draft (subject
`<dates>: Salt Lake City 2 Week Playlist`; body: intro, playlist link, genre line linking the site, TuneMyMusic
line, "All N shows are on the site →", reply/forward/sponsor lines, then the tip note last) and never sends it; Jay OKs the send.
`build_issue.py` does not cover Salt Lake. Details: project doc `kit-salt-lake-pilot.md`.

## Steps, in order
1. **Inbox check.** Open the hello@2weeksoundcheck.com webmail and look for FormSubmit
   "Report:" messages. Fix flagged listings in step 2 and tell Jay what changed.
2. **Refresh venues.** Follow `REFRESH.md`: re-collect all 22 venue files (today → +6 months),
   run `build_ics.py` and `build_site.py`, append to `log.md`, commit and push.
   Then Chicago: follow `chicago/REFRESH.md` (43 venue files in `chicago/shows/`; parallel
   subagents work well), run `python3 build_ics.py chicago/shows chicago-shows.ics --city chicago`
   and `python3 build_site.py --city chicago`, append to `chicago/log.md`, commit and push.
3. **Playlists.** Names and the no-dated-copies rule: top of `PLAYLIST.md`. Follow `PLAYLIST.md` steps 1–4b-2:
   work out the tracks for `Seattle — 2 Week Soundcheck` (today → today + 13 days), then
   `Seattle · Frelard — 2 Week Soundcheck` and `Seattle · Downtown, Seattle Center & SoDo — 2 Week Soundcheck`
   (headliners + openers), refresh each standing playlist in place, update their `playlists.json` entries in place
   and `previews.json`, run `build_site.py`, commit and push. The site and Playlists page update from this.
   Then Chicago: `python3 lineup.py --city chicago` for `Chicago — 2 Week Soundcheck`, and
   `lineup.py --city chicago --area "<name>"` for the Wicker Park & Logan Square, West Loop & Pilsen and
   North Suburbs ones (headliners + openers, as Frelard); entries in `chicago/playlists.json` updated in place;
rewrite `chicago/previews.json`; `python3 build_site.py --city chicago`.
   Then the 8 genre playlists per city (`PLAYLIST.md` step 4c; Seattle got Funk & Blues on Oct 25, 2026): look up new headliners on Last.fm,
   seed the Genre Review page, and once Jay has confirmed their genres there, refresh each
   genre playlist in place and update `genres.json` and `genre_playlists.json`. No dated copies. Start the lookups early
   so Jay can review while the venue refresh runs. Do Seattle and Chicago genres as separate
   Genre Review weeks (`meta/current` = `seattle-<start>` then `chicago-<start>`; set `meta/current.genres` to the city's genre
   list, 8 chips for both cities); only
   research artists Jay leaves undecided, from the artist's own site or Spotify bio.
4. **Build the issue.** Run `python3 build_issue.py --check-links` (Seattle) and
   `python3 build_issue.py --city chicago --check-links` (Chicago; writes `chicago/issues/`).
   Build each as its own beehiiv post: subject `<dates>: Seattle 2 Week Playlist` /
   `<dates>: Chicago 2 Week Playlist`. The Chicago issue's neighborhood section is Wicker Park & Logan Square
   instead of Frelard. Seattle steps below; Chicago is the same. It writes
   `issues/<start>.html` (the issue), `.txt`, and `issues/<start>-check.txt` (the check email),
   and prints any warnings. Every issue has BOTH playlists; if it warns the Frelard one is
   missing, build it first. In beehiiv, create a blank post:
   - Title (subject): `<Mon D>–<D>: Seattle 2 Week Playlist`
   - Subtitle (preview): the preview text build_issue.py prints.
   - Content, in order, from `issues/<start>.html`:
     1. Intro line ("Two playlists for <dates>: the top three songs from every artist playing. When something grabs you, the show and its ticket link are on the site.")
     2. Heading "All of Seattle", its line, then a pink (#D6336C, bold) Button block
        "▶ Listen to the Seattle playlist on Spotify"
     3. Heading "Frelard", the "I live in Ballard..." line, then a Button
        "▶ Listen to the Frelard playlist on Spotify". Use Button blocks, never the generic
        link embed (it renders as a broken card).
     4. Heading "Just want one genre?", its line, then the 8 genres as Button blocks stacked in
        ONE column (never side-by-side columns: they squish on phones). Each button: size small,
        full width, pink #D6336C, white text, padding 10/12, label = genre name, linked to that
        genre's standing playlist in `genre_playlists.json` (Jay, Oct 18, 2026). Every label must
        carry the bold mark: when cloning a button in the TipTap editor, create the text with
        `schema.marks.bold` (Chicago's Funk & Blues went out unbolded on Oct 25, 2026).
     5. The "Not on Spotify? Copy either playlist..." line, linked to `newsletter.json` `transfer_url`
     6. A divider, then: "All <N> shows are on the site →" (filter by date, neighborhood, venue
        or artist), the neighborhood ask ("Reply and tell us where"), the share ask ("Please share
        this with friends: forward it to them..."), and the sponsor line ("Sponsor an issue. Just reply to this email").
     7. Last, at the very bottom: the "Keep the lights on" tip note and "Chip in a few bucks →"
        button (wording in `tip_note.py`, link from `donate.json`, the site's Buy Me a Coffee).
        Every city, beehiiv and Kit (Jay, Dec 4, 2026). Never say Jay does it all by hand.
   - Post style (Style > Post > Link): links bold, not italic, not underlined, color #D6336C.
   - Author: the "2 Week Soundcheck" guest author only; byline hidden. No lyrics. Never Jay's name.
     Replacing the editor content can reset the title and authors, so re-check the header after edits.
5. **Check newsletter (Jay only).** Two things reach Jay before anything goes out:
   - The beehiiv **Send test** of the real issue, to hello@ (it lands in the webmail's Promotions tab).
     beehiiv tests can only go to hello@, so forward it to Jay from the webmail: open the message,
     click Forward, pick "Compose email with external images", click into the To field and confirm
     it has focus before typing (stray keystrokes trigger webmail shortcuts).
   - The **check email** from `issues/<start>-check.txt`, sent to Jay only (address in the private
     project notes and Claude's memory, never in this repo) via the Gmail connector. Before sending,
     open every link in the beehiiv test in the browser (both playlists, the copy tool, the site)
     and mark each ✓ or ✗ in the LINKS section; add any skipped artists, venues that failed to
     refresh, and reader reports under FLAGS.
6. **Send only with Jay's OK.** Send or schedule only after Jay says OK, in the chat or by
   replying to the check email. Never send without his explicit go-ahead. In beehiiv's send
   settings choose the segment, never All subscribers: the Seattle issue to "Seattle readers",
   the Chicago issue to "Chicago readers" (refresh both segments first). One check email per city.
   There is no separate playlist email any more; everyone else gets the newsletter as a subscriber.

## Plan from Oct 25, 2026: spread the work over the week (Jay)
Sunday is send-only. Wed–Thu: inbox check, venue refresh (scripted feeds + a two-week diff; full
sweep monthly), site rebuild, genre decisions. Fri: all playlist refresh plans, both
issues built, beehiiv drafts set up (segments, tests, check emails). Sat: Jay's OK. Sunday
~9 AM: Chicago send; Sunday evening (12+ hours later): Seattle send. The playlist window still
starts on the Sunday.

## Already automatic
Playlists page, "updated" date on the site, iPhone calendar feed (from step 2),
signup form, and the beehiiv welcome email for new subscribers.
