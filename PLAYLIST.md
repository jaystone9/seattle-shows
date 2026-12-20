# Sunday playlist procedure (run when Jay asks)

> **Playlist names (Jay, Nov 29, 2026; supersedes every older name pattern in this repo).** City first, then neighborhood or genre, brand last after an em dash, so names read on a phone (Spotify's library cut off everything after "2 Week Soundcheck ·"):
> - City: `Seattle — 2 Week Soundcheck`, `Chicago — 2 Week Soundcheck`, `Salt Lake City — 2 Week Soundcheck`
> - Neighborhood: `Seattle · Frelard — 2 Week Soundcheck`, `Seattle · Downtown, Seattle Center & SoDo — 2 Week Soundcheck`, `Chicago · Wicker Park & Logan Square — 2 Week Soundcheck`, `Chicago · West Loop & Pilsen — 2 Week Soundcheck`, `Chicago · North Suburbs — 2 Week Soundcheck`
> - Genre: `<City> · <Genre> — 2 Week Soundcheck`, e.g. `Seattle · Folk & Country — 2 Week Soundcheck`, `Salt Lake City · Pop — 2 Week Soundcheck`
> - Spotify's current name is the source of truth: match playlists by `id`, never by name, and copy Spotify's name into the JSON if they differ.
>
> **Salt Lake City is paused (Jay, Dec 20, 2026):** don't plan or refresh its 9 playlists. They keep their last songs and the "older playlist" description until it relaunches.
>
> **No dated copies at all (Jay, Nov 29, 2026).** Only the 32 standing playlists exist: Seattle 11 (city, Frelard, Downtown/Seattle Center/SoDo, 8 genres), Chicago 12 (city, 3 neighborhoods, 8 genres), Salt Lake City 9 (city, 8 genres). Same id and link forever, refreshed in place every Sunday. Never build a weekly dated copy of any of them, and never add an `"archive": true` entry or a `genre_archive.json`. All 141 old dated copies were deleted from Spotify on Nov 29, 2026, and their entries removed from the repo. Why: Jay's library was crowded and he opened an old dated copy thinking the playlists were behind. If a check ever seems to want a dated copy, change the check.
>
> **The weekly routine (save-once, since Nov 22, 2026):**
> - **Every Thursday (prep branch `prep/<Sunday>`):** work out next window's tracks for every standing playlist and save the refresh plans in the builder page's storage (`scbPLANS` / `scbSTAND`) and `tools/plans/`. Do NOT refresh them yet.
> - **`playlists.json` / `genre_playlists.json` each week (on the prep branch):** each standing playlist appears exactly once, with its unchanging `id`/`url`, its current Spotify `name`, the new `start`/`end`, the new `songs`/`artists`, and in `playlists.json` `"standing": true` (plus `"area"` for neighborhoods). Update the entries in place; nothing else goes in these files.
> - **Every Sunday (needs Jay's laptop):** refresh every standing playlist (city, neighborhoods and genres) with `SCB.refreshPlaylist` from the saved plans, then `python3 check_week.py --mark genres` (that mark means all standing playlists). Until this is done the site's labels show the new week while the playlists still hold last week's songs, so do it first thing.
> - The steps below describe how tracks are chosen and how the builder works. Wherever they say "build", the result goes into the standing playlist with `SCB.refreshPlaylist({id, tracks, description})`; `SCB.buildPlaylist` is only for creating a brand-new standing playlist (a new city, neighborhood or genre), once.

> **Empty playlist this window (Jay, Dec 20, 2026).** When a standing playlist has no artists playing in the new window, don't refresh its songs (it keeps last week's). Instead set its Spotify description to: "No new <Genre> shows in <City> for <dates>, so this is an older playlist. New songs next Sunday, <Mon D>." (neighborhood: "No new shows in <Neighborhood> for ..."). Thursday prep writes that text as the plan's description; on Sunday, for a plan with no tracks, call `SCB.api('/playlists/<id>', {method: 'PUT', body: JSON.stringify({description})})` only. The next refresh with songs puts the normal description back.

> **Three weeks of previews and genres (Jay, Nov 13, 2026).** The site now shows a rolling two weeks from *today*, not from Sunday, so by Saturday it reaches six days past the playlist. Playlists are still built for two weeks (Sunday → Sunday + 13). But `previews.json` (the "hear them" buttons) and the genre confirmations in `genres.json` must cover **three weeks** (Sunday → Sunday + 20) for every city. List those acts with `python3 lineup.py --days 21 --start <Sunday>` (add `--city …`). `build_site.py` tags genres for the same three weeks.


Part of the Sunday run: see SUNDAY.md for the full order (inbox check, venue refresh, this playlist, newsletter).

Jay prompts this manually each Sunday ("run my Seattle Shows playlist"). Do not email until the playlist is fully built. This needs the desktop app's built-in browser: a cloud-only session (e.g. one started by the weekly scheduled task) can't do it, and the Spotify connector can't build multi-artist playlists.

1. Window: today through today + 13 days.
2. Headliners: from `shows/*.json` in this repo, take each event in the window that isn't cancelled/postponed, and use the headliner only (title text before " (with", " w/", " with", or a ":" tour suffix). Skip themed nights, DJ parties, tribute acts, open mics, showcases, jams, dance nights. Deduplicate and keep show-date order.
3. Build the playlist with the **playlist builder** (set up Oct 14, 2026), in the Claude desktop app's built-in browser, where Jay is signed in to Spotify as Jayst0ne:
   - Playlist: the standing `Seattle — 2 Week Soundcheck` (id in `playlists.json`). No dated name, no new playlist.
   - Each headliner gets the first 3 songs under "Popular" on their artist page (Jay, Oct 13, 2026: 3 per artist; it was 5 before). If the artist isn't on Spotify or the match is ambiguous, skip and note it.
   - **How it works.** Spotify app "2 Week Soundcheck playlist builder" (developer.spotify.com, owned by Jayst0ne, development mode, client id `263893bd4f2d4e5080cb0c67f18bdb92`, redirect https://2weeksoundcheck.com/tools/playlist.html). The page `tools/playlist.html` (noindex, not linked) does Spotify sign-in (PKCE; token kept in that browser) and exposes `window.SCB`. If it says "Not connected", click Connect Spotify and have Jay click Agree. Spotify removed the top-tracks API and popularity in Feb 2026, and the connector's song order doesn't match the Popular list, so songs are read from the web player.
     a. Tab A = `https://2weeksoundcheck.com/tools/playlist.html`. `await SCB.findArtists([...names])` → `{status: ok|ambiguous|none, id, candidates}` per name (exact normalized-name match). For "ambiguous", pick the right one by opening the candidates (e.g. local/Seattle, recent releases), or skip. Batches of ~40 names per call keep under the 45s javascript_tool cap.
     b. Tab B = open.spotify.com (any page). Define `harvest` (below) and run `await harvest([...artistIds])` in batches of ~40 → `{artistId: [{id, song}, …3]}` straight from each artist page's Popular list (~0.5s per artist).
     c. Tab A, on Sunday: `await SCB.refreshPlaylist({id, tracks: [...track ids in show order], description})` (replaces all songs, keeps the link, name and followers). Only for a brand-new standing playlist: `await SCB.buildPlaylist({name, description, public: true, tracks})` → `{id, url, added}`, once.
     ```js
     window.harvest = async function (ids, n = 3) {
       const out = {}; let prev = null;
       for (const id of ids) {
         history.pushState({}, "", "/artist/" + id); dispatchEvent(new PopStateEvent("popstate", { state: {} }));
         let rows = [], t0 = Date.now();
         while (Date.now() - t0 < 12000) {
           await new Promise(r => setTimeout(r, 250));
           rows = [...document.querySelectorAll('[data-testid="tracklist-row"]')].map(r => { const a = r.querySelector('a[href*="/track/"]');
             return a && { id: a.getAttribute("href").split("/track/")[1].split("?")[0], song: a.innerText }; }).filter(Boolean);
           if (location.pathname.endsWith(id) && rows.length && rows[0].id !== prev) break;
         }
         out[id] = rows.slice(0, n); prev = rows[0] && rows[0].id;
       }
       return out;
     };
     ```
   - Keep the Claude desktop window in front (hidden panes throttle timers).
   - Fallback if the builder breaks (e.g. token or app problem): the old web-player method: on the playlist page set the "Search for songs or episodes" input (native value setter + input event) to "<title> <artist>" and click `[data-testid="add-to-playlist-button"]` in the matching row; ~426 tracks took ~15 minutes. The Spotify connector's generate_playlist can't do exact track lists — don't use it.
4. Update the standing citywide entry in `playlists.json` in place (start, end, songs, artists, per_artist: 3, skipped; keep id, url, name and `"standing": true`). No new entries.
   Also rewrite `previews.json`: for every show in the window, `{"<show title as in data/seattle.json>": {"artist": id, "track": id of the artist's #1 Popular song, "song": name, "name": search name}}`. You already open each artist page while building the playlist, so take the first track there. This powers the Preview buttons in "The next two weeks".
   Run `python3 build_site.py`, commit and push.
4b. **Frelard playlist** (Ballard + Fremont small rooms: Sunset, Tractor, Conor Byrne, Hidden Hall, Nectar, Add-a-Ball). Build it right after the Seattle one, same window:
   - Run `python3 lineup.py --area Frelard` (add `--json` for a machine-readable list; `--start YYYY-MM-DD` for a window that began earlier, e.g. building Sunday's playlist mid-week). It lists every headliner AND opener at the Frelard venues, with names already cleaned for search. The openers are the point: small rooms are where the discovery is.
   - Its playlist is the standing `Seattle · Frelard — 2 Week Soundcheck`. Same playlist-builder method as step 3: every act gets its first 3 Popular songs (reuse the headliners' songs you just collected for the Seattle playlist). Never more than 3 per artist in either playlist. Skip anyone not on Spotify or ambiguous (common for local openers, and for very common names) and note them. A bill like "A x B" is two artists; search each.
   - Update its entry in `playlists.json` in place (`"area": "Frelard"`, `"standing": true`; new start, end, songs, artists). The Shows page's "Frelard" tab and `?area=frelard` link, the Playlists page and the newsletter's Frelard button all come from it. The citywide entry stays the one without `area`.
   - Run `python3 build_site.py`, commit and push.
4b-2. **Downtown, Seattle Center & SoDo playlist** (Jay, Nov 17, 2026; first one due with the Nov 22–Dec 5 window). One playlist for all three neighborhoods together: Showbox at the Market, Showbox SoDo, The Paramount, Benaroya Hall, The Triple Door, Climate Pledge Arena, The Vera Project, WaMu Theater, T-Mobile Park. Built exactly like Frelard: `python3 lineup.py --area "Downtown, Seattle Center & SoDo"` (headliners AND openers, top 3 Popular songs each, skip symphony programs and "special guests"; a bill like "A & B" is two artists), in the standing `Seattle · Downtown, Seattle Center & SoDo — 2 Week Soundcheck`, its `playlists.json` entry (`"area": "Downtown, Seattle Center & SoDo"`) updated in place. The site shows it as a third choice under "Pick a playlist", the Playlists page lists it, and `build_issue.py` adds its section to the Seattle newsletter (it warns if the playlist is missing). `build_site.py` `AREAS` groups the three neighborhoods under that one name.
4c. **Genre playlists** (added Oct 14, 2026). Eight standing Spotify playlists per city, one per genre, listed in `genre_playlists.json` (same ids every week; the site's genre chips and `?playlist=<slug>` links come from it). Headliners only, top 3 Popular songs each, in show order; an artist can be in up to two genres. Genres must be verified by a third party, never guessed (Jay, Oct 14, 2026). **Chicago** (from Oct 19, 2026) has its own in `chicago/genre_playlists.json`, named `Chicago · <Genre> — 2 Week Soundcheck` (Seattle's are `Seattle · <Genre> — 2 Week Soundcheck`); same rules, same shared `genres.json`. Chicago has an eighth, **Funk & Blues** (Jay, Oct 20, 2026): Chicago blues, soul-blues, blues bands and funk bands (Kingston Mines and Buddy Guy's fill it every week); blues-rock acts usually pair it with Indie & Rock, funk acts with Hip-hop & R&B. Neighbors: Indie & Rock, Folk & Country, Hip-hop & R&B, Jazz. A city only shows genres it has playlists for (`build_site.py` `city_genres`), (Seattle got its own Funk & Blues on Oct 25, 2026, so all three cities now have eight). When Jay leaves artists undecided on the Genre Review page, look them up on the artist's own site or Spotify bio (Last.fm tags can point at a same-name act: Chinchilla and DICE did).
   - `genres.json` holds every confirmed artist → genres (`[]` = left out). Only artists not in it need a decision.
   - New artists: look them up on Last.fm in Jay's Chrome (the workspace can't reach Last.fm; the API key is on last.fm/api/accounts, never in this repo): `artist.getinfo` + `artist.gettoptags` with autocorrect=1, written as `show|name|lastfm name|listeners|tag:count,...` lines, then `python3 genre_tags.py lookups.txt` sorts them into ok / check / flag.
   - Jay decides the check and flag artists (and can override any) on the Genre Review artifact page: seed its `weeks/<start>` document and `meta/current`, then read his choices from `weeks/<start>/decisions`. Add every decision to `genres.json`.
   - Refresh each playlist in Tab A: `await SCB.refreshPlaylist({id, tracks, description})` (replaces all songs, keeps the link and followers). Update `songs`, `artists`, `start`, `end` in `genre_playlists.json`, run `python3 build_site.py`, commit and push.
   - **Salt Lake City** (Nov 10, 2026): its genre playlists take the top **5** Popular songs per headliner (`per_artist: 5`), because the city has far fewer acts; `harvest(ids, 5)`. Everything else stays at 3.
   - No dated genre copies (Jay, Nov 29, 2026): the standing playlists are the only ones. Don't create `genre_archive.json`.
5. Run `python3 build_issue.py` to draft the newsletter issue (issues/<start>.html to paste into beehiiv; subject and preview text are printed). Keep it short. Never quote lyrics.
6. No separate playlist email (Jay, Oct 14, 2026). The links, counts and skipped artists go into the Jay-only check email (`SUNDAY.md` step 5); everyone else gets the newsletter as a subscriber.
