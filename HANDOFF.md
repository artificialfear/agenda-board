# Agenda Board — handoff

## 12/15/2026: hidden failures (build 2.44.1, branch overnight-2026-12-15 until Mat merges)
- PeerJS's cloud is only needed to ADD devices: ptest.js / rtap.js / stage.src keep live connections on service errors and `redial()`;
  remote.html / tap.html ignore service errors while connected.
- ptest / rtap / lunch `save()` falls back to memory when localStorage throws. `scoresCall` gives up after 45 s; a failed `set` retries
  every 20 s up to 8 times (`op.tries`); `jobEffortCap` retries while the job is still marked missed.
- tests/outage_smoke.py (7, fails 4+ on 2.44.0) uses the real PeerJS library and a local server. Run suites one at a time: five at once
  makes lunch_smoke miss its timing.
- ptest_smoke "no scores drawn" looks for a unique marker now (a code comment had matched the old phrase).

## ▶ START HERE — session summary 11/18/2026 (live: board 2.40.0 MAP schedule — see 12/7 — see 12/3 + 12/1 below, ClosingScores v1.16 @19, AgendaFill v1.2, Dojo v82)
**Where things are**
- Apps Script project "Class Agenda – Daily Slide Updater" 1tptuE3iTnOfA3KI-tAFGK6qCTdEKTFgWh6OiK6WpGoKXvKDLe9tdj_TG (ClosingScores.gs,
  AgendaFill.gs, NinjaGoals.gs, Code.gs — Code.gs not in repo); web app deployment AKfycbw9… @16. Daily Rehearsal deck
  1GVCu1ReJy-BPLXHb7omH8ijtz_c-XRWcftUtRguLMjY · Band Ninja Day deck 1HLmyd7srbW3C_vkgyAofsAeZ3T4afLs5PmqXTEIKIYU · Content Pool
  1GeHtIMEPq2RIuceFiaXBoGpsz9tYpx442Q7AbzYp79E (Board Settings, Agenda Plan, Agenda Focus, Playing Tests) · Band Ninja Tracker
  1SMjkABPZx4e1wHdsZ3aRcmyw17SfEYueodGK_UQICIw.

**Current state**
- Class jobs (Percussion Captains 1st/4th/6th/7th, Stage Managers all blocks); rotation in localStorage agendaBoard.perc.
- 2.25.0 "TODAY'S JOBS" card drawn by the board on the slide (SJ_GEO, slide EMU); two taps on a name = absent → next in line,
  absent student owes the turn (perc.owe); Undo swap on check screens. 2.27.0 tap the card = hidden for that class, 🥁 JOBS tab back.
- 2.24.0 AI voice (Piper Amy, 133 names) built, clips in private Drive folder 1GwFK_zPbUZL4e6O4MUzWHqDf4OSa1AI9; turned OFF by Mat
  ("Say job names" = No → chime only).
- Playing tests: 1–5 rubric (Hub v93, column H "Out Of"); v1.11 test name reads WORK SESSION first, skips "Playing Test Today";
  v1.13/2.28.0 make-ups use the block's last real test (≤30 days) when the slide names none, labeled "Make-up (test given …)".
- AgendaFill v1.2: Board Settings rows 18–22 "Warm-up <block>" go first in WORK SESSION each morning; boxes fill their card
  (108 pt; 407 pt wide, 1st Block 295 pt by its QR); 92% line spacing set via Slides API; 4 one-line items fit at 16 pt.

**Decisions**
- Jobs card drawn by the board, not written into Slides (instant swaps, no names in decks). Absent = next in line; absent goes next class.
- Voice: Amy, private Drive, whole roster — then off for now (keep the work).
- Work Session fit by reclaiming box space at 16 pt; the closing table can't shrink (cell padding isn't settable by API).
- Apps Script setLineSpacing throws "Invalid argument: spacing" → spacing set once via Slides REST; calls wrapped in try/catch.

**Open**
- 2.23.0 git history still has two real student names (comment/changelog; gone from current files). Offered a history scrub (force
  push); Mat hasn't answered.
- Voice pronunciation review pending (only if voice comes back).
- Rebuilt Work Session boxes need 92% line spacing re-applied; changed slide layouts need SJ_GEO updated.
- Untested in class: 2.15–2.30, especially slide jobs card, make-ups, warm-ups, welcome themes on the ViewBoard (emoji/perf).

**Next**: get Mat's in-class feedback (warm-ups first live 11/19, jobs card, make-ups); ask about the history scrub.

## 12/9/2026: More panel (build 2.42.0, board only)
- Mat (voice): bottom buttons "too jumbled"; the closing scores pop-up covered them. Chose: short bar + More; one-tap = Timer, Rhythm.
- #leftBar = btnTimer, btnRhythm, btnMore (+ overrideBadge); z-index 21 → 42 (above timer 30, book/seats/map/adView 34, scores 35,
  packup 40). #moreSheet (z 43) groups .mg Class (btnScores, btnJobs, btnSeats, btnConcert) / Music (btnBook, btnArtic, btnMap) /
  Club (btnClub1/2). Buttons kept their ids, handlers and body-class display rules; the body.timer-open hides for them were removed
  (room in the panel). sync() every 1 s: .mg.empty when no shown button, More hidden when 0, .dot = Map has-today. place() opens
  above the bar (below it when the bar is at the top). Closes on a tool click, outside pointerdown, Escape, 20 s idle. wake() stays
  awake while it's open. window.__more {open, close, sync}.
- Tests: tests/more_smoke.py (16); smoke.py / concert_smoke.py use avail() (computed display) + more_click() for moved buttons.
  smoke 93, concert 17, perc 124, season 31, ptest 36, practice 41, rtap 54, stage 43 green. lunch_smoke "opens with countdown to
  pack-up" fails on main too (pre-existing, date-dependent; not looked into).

## 12/9/2026: Concert display, stage.html (separate page; index.html untouched)
- Mat: portable ViewBoard (same model as the band room) in the gym for the Winterlude concert; didn't want YouTube (network) or
  someone running it. Chose: runs automatically, manual control as backup (gym has a network, so a phone remote too), no credits
  roll, Winterlude poster colors (not navy/gold).
- Source tools/stage/stage.src.html → `python3 tools/stage/build_stage.py` → stage.html (inlines Jost 300–600 from
  assets/jost-*.woff2 (OFL, assets/JOST-LICENSE.txt), assets/winterlude-flake.webp (cut from the poster PDF's JPEG by color-to-
  alpha against the per-row background, small stars removed) and ptnet.js). Only lib/peerjs.min.js loads later (remote only).
- CONCERT block at the top of the source = all concert text (program from Mat's Winter Concert Program doc / Slides
  1VB9oIh2m49HI0IeJcnc3GTs9nr1v8OzKb8sDJWNS9JI). start "18:00" = board clock; pre-show before, concert scenery after, every day
  (so it can be tested any time).
- Auto: pre-show loop PRESHOW_ORDER (title 24 s with countdown inside the last hour, else "Tonight at 6:00 PM"; prog0–3 by
  band.group; etq; guest), footer countdown on non-title cards. Concert: scenes aurora/crystals/flake rotate every 150 s
  (SCENES/SCENE_SECS); snow ~62% and slower. No ensemble-by-schedule guessing (a late start would show the wrong band).
- Manual: ITEMS = title, then per band Up next + each piece, then Thank you. Next from Auto/Scenery = idx+1 (idx kept).
  State in localStorage stage.state, restored only if < 2 h old. Keys: →/PageDown/Space/Enter, ←/PageUp, B/./W clear, A, S scene,
  F full screen, Home/End; F5/Esc swallowed (clicker slideshow key must not reload). First tap = full screen (+ 8 s control bar).
  navigator.wakeLock requested (https only). Remote: PeerJS id ravenband-stage-v1-CODE (stage.code in localStorage), state
  pushed to every remote on each change; stage-remote.html?c=CODE.
- Canvas: #aurora ≤480 px wide (CSS-scaled, soft), #fx ≤1920 wide (stars, crystals, snow). Hills = inline SVG.
- Tests: python3 tests/stage_smoke.py (29, fake clock + ?peerfake=1 remote); old_browser_test scans the stage source.
- 1.0.1: Mat saw WINTERLUDE clipped in full screen (title was 15.5vmin + 62vmin flake = only ~24 px spare at 16:9, clipped at
  16:10). Now 13.5vmin/54vmin and card > .inner > .fit; fitCard() scales .fit to fit 90% x 84% of the screen (on show, resize,
  fonts.ready). Test: "every card fits" at 1920x1080, 1366x768, 1280x800, 1024x768, 4K (every pre-show card + every item).
- 1.1.0 (Mat 8:22–8:24): remote stuck on "Connecting to CZWS" with the phone on cell data and the board on school Wi-Fi (both
  online; the board's code showed, so the board reached 0.peerjs.com). Cause (likely): PeerJS's TURN relays are only on port
  3478 and the school firewall blocks them, so the WebRTC link never opens and PeerJS raises no error. Fix: stagerelay.js =
  second route over HTTPS via ntfy.sh (board EventSource on <topic>-c, phone on <topic>-s; topic = ravenband-stage-v1-wl7q-
  <code>-c/s). Board always listens on both; relayUsed → it also posts state to the relay. Phone: relay + PeerJS in parallel,
  command goes direct if open else relay; ids dedupe; direct dial gives up after 12 s and retries every 30 s. Unverified:
  whether the school web filter allows ntfy.sh (couldn't reach it from the build environment). Test: relay-only remote
  (?nopeer=1). Mat also asked for "much larger" text: fitCard now scales every card UP to 92% x 82% (max 2.2x); settled Now
  Playing fits a 28%-high strip at the bottom; Up next pieces stacked; Now playing kicker split (band name under composer).
- 1.2.0: #bWelcome / remote #welcome = cmd("go", 0) (hold the title). CONCERT.programUrl → QR (lib/qrcode.js inlined by the
  build, level L, made once) under the countdown pill. URL = Slides /preview of the program deck (owner mathew.t.graham@gmail.com;
  was PRIVATE on 12/9, Mat needs it link-shared). Test decodes fine from a 1080p screenshot.
- Open: confirm on the real portable board (fonts/perf on the old Chrome, full screen, sleep timer). Spring concert: edit CONCERT.

## 12/9/2026: Concert Day screen (build 2.41.0, board only; concert was that night)
- Mat: a Concert Day slide on concert day with his "no questions" rule (ask yourself 5 questions; ask three peers first) +
  abbreviated details. Chose: ALL bands' times (not just the class's own), and replace the agenda slide all class (not
  before-the-bell only, not a button only).
- concert.js (loaded after season.js; uses window.__board + __agendaBoard-style shown()): #concert (z 7: above slide/tapCatch/
  slideJobs, below leftBar 21, timer 30, seats/book 34, scores/jobsChk 35, packup 40). body.on-concert hides #slideJobs,
  #linePill, #ninjaCd, #slideFx. Shows when today matches "Concert dates" (own parser, same format as season.js) AND a class
  block is on screen (not welcome, not Club) AND "Concert screen" isn't Off. #btnConcert (📋 Agenda / 🎺 Concert) = per-class
  flip in memory; resets when the class changes. show() and remoteConfig() call window.concertSync; also every 5 s.
- BLOCK_GRADE maps block → grade to highlight the row whose band name contains it (1st 8th, 3rd/4th 7th, 6th/7th 6th).
- Rule text is hard-coded in concert.js (RULE). Mat's items 3–4 said "you/your" while 1–2 said "I"; made them all "I/my".
- Board Settings rows added (Content Pool, rows 30–34): Concert times / place / attire / bring / screen; row 24 Concert dates
  = "12/9 Winterlude: Winter Band Concert". Values from the Hub's Letters tab (E261025093033): 6th 5:30/6:00, 7th 6:15/6:30,
  8th 6:45/7:00; J hall entrance; attire from the letter (shortened).
- Tests: tests/concert_smoke.py 17 (break-checked: never shows → 5 fails); old_browser_test scans concert.js. smoke 93,
  season 31, perc 124 green.
- Open: spring concert → update the Concert dates/times rows (the screen follows them). Not seen on the ViewBoard before 3rd Block.

## 12/7/2026: MAP testing schedule (build 2.40.0, board only)
- Mat sent the MAP schedule (screenshot): 1st 12:05–12:40, 2nd 12:40–1:15, 3rd 9:30–10:15, 4th 10:15–11:05, 6th 1:15–1:55,
  7th 1:55–2:30; Mon–Thu 12/7–12/10; pack-up 6 min before each end (= packMinutes default); wanted a Settings on/off toggle.
- settings.mapOn (default true) / mapStart "2026-12-07" / mapEnd "2026-12-10" + schedules.map (time-ordered: 3rd, 4th, 1st, 6th, 7th).
  isMapDay(d) → dayType "map" on school days in the range; beats the IF day (no Club, ninjaOnIf doesn't fire); the menu's
  IF/Ninja switches still override for one day (IF off on a MAP day goes back to "map"). fixSettings() adds schedules.map to
  saved settings that predate it (Object.assign is shallow) and sorts it; called at load, Save, Reset, Import.
- Welcome "· MAP Testing", menu "Off: MAP testing schedule", testStartUrl uses the day's own schedule.
- Lunch & Learn untouched: 8th 11:15–11:40 still fits; 7th 12:15–12:35 sits inside MAP 1st Block, so it never shows (waits while
  a class is on). Season smoke slide cases moved from 7:43 to 12:03 on 12/9–12/10 (those are MAP days now).
- Tests: smoke.py 12 MAP CASES + "MAP schedule: toggle, old settings, pack-up, labels" (break-checked: isMapDay off, fixSettings off). 93/93.
- Open: next MAP window → change the dates in Settings (and the times in "map" if the bell schedule differs).

## 12/4/2026: seating chart zoom (build 2.39.0, board only; LIVE 12/4 ~7:50 AM)
- sz {z 1–5, tx, ty, w0, h0, page}; seatsLay places the canvas by left/top/width/height (pan clamped, 40 px past the edge);
  seatsZoomAt keeps the point under the finger; seatsSharp re-renders 0.25 s after zooming into a spare canvas (≤ 4096 px a side).
  Pointer events: 1 finger pans (zoomed), 2 pinch, tap/double-tap; wheel; keys + − Esc. Smoke "seats: zoom, pan, fit" (break-tested).

## 12/3/2026 evening: 💺 Seats (build 2.38.0 + ClosingScores.gs v1.16; LIVE 12/4 ~7:25 AM: script @19 by clasp (live matched 14b0ecd first), board pushed)
- Mat: "add the flipped versions of each grade [seating chart PDFs] to their daily agenda slide for quick reference". Choices:
  a 💺 Seats button (not on the slide itself), PDFs sent through the private script (not shared by link).
- Server a=seats&block=[&have=] → boardSeats_: grade from CLOSING.BLOCK_BANDS, newest PDF in CLOSING.SEATS_FOLDER
  (10EmjtjI8KZpsS_iUKUlujFYGLbaPSlkg; Board Settings "Seating charts folder" overrides, "off" = none) named "...Nth grade...flipped...";
  {ver: id:updated, name, pdf base64} / {same} / {none}. No new permissions (DriveApp already used).
- Board: seatsSync on class change + every minute (refetch after 10 min, have=ver), memory only (names), button #btnSeats
  (💺 = Unicode 6, ok on the ViewBoard), overlay #seats + canvas drawn by lib/pdfjs (loaded on first open). Hidden on Club / timer.
- Tests: closing_gs_test.js (seats block, break-tested), smoke.py "seats: flipped chart per class" (made-up PDF; checks drawing,
  close at class change, not in localStorage, no button for a grade with no chart). 80/80 smoke.
- Deploy order: ClosingScores v1.16 first (clasp, deployment AKfycbw9… → new version), THEN push the board.
- Flag for Mat: the 5 PDFs in that folder are "Anyone with the link" in Drive; restricting them doesn't affect the board.

## 12/3/2026: scoreboard → Stage Managers (build 2.37.0, board only)
- Mat: after Yes/No on Percussion Captains, close the score screen and show the day's Stage Managers until answered.
  Chose: close only when EVERYTHING is in (3 scores + close-phase jobs, whichever is last); 3rd Block = after the 3 scores;
  stays until answered or the next class starts.
- closeDone(blk)/closeJobsDone(blk); closingNext(was, blk) from scoresTap + jobSet (transition only, big scoreboard only,
  1.2 s delay CLOSE_NEXT_MS) → scoresClose + stageNow(blk) = jobsChkOpen(blk, "after", stageUntil) and packDone[<block> after]
  so the after-bell pop-up doesn't repeat. stageUntil = next block start in daySched after pack.end (last block: +15 min).
  Bell: keepAfter leaves an open after-mode check for the ended block up. After-bell auto-open now skips if every after-job
  is already answered. Score-phase pill hidden while the jobs check is open. jSub says "end of class" before the bell.
  Ninja close-mode check → stageNow when the close jobs are answered.
- Tests: perc_smoke.py 124 (flow section 6b; break-checked closingNext + keepAfter). lunch_smoke "opens with countdown to
  pack-up" fails on main too (pre-existing, not from this change).
- Open: try it in class.

## 12/1/2026: faster queue (build 2.36.0, ClosingScores.gs v1.15; with Dojo v89 / Hub v118 in raven-hub-code)
- DEPLOYED: ClosingScores v1.15 @18 (12:17 PM, via Chrome, live was v1.14 exactly); Dojo v89 + Hub v118 via deploy.sh.
- Mat: make the whole line faster (join → Hub, Call/pass → student, board). Board LINE_EVERY 3 s (smoke "line count refreshes
  within 4 s", break-tested at 6 s); boardLine_ cache 2 s. See raven-hub-code CLAUDE.md "Faster queue".
- BUG FOUND: version.json was EMPTY from 2.33.0 to 2.35.0 (a Python one-liner opened it for writing before reading it), so
  checkBuild's r.json() failed and open boards never self-reloaded; the ViewBoard probably stayed on 2.32.0 until a manual refresh.
  Fixed (2.36.0) + smoke "version.json matches BUILD". Bump version.json by reading it first, then writing.

## 12/1/2026: pass-off line "not populating" (build 2.35.0, ClosingScores.gs v1.14)
- Mat: students show in the Hub's line but not on the board. Checked: Pass-Off Line columns match boardLine_ (blank Status
  = waiting, per raven-hub-code src/PassoffLine.js); live a=line answered correctly from Mat's Mac board settings (11:27);
  boardLine_ run in Node on today's rows with blanks counts them. Today's rows: most students closed 10–60 s after joining.
  Cause: board polled every 30 s + script cached 20 s → up to ~50 s behind, so short waits never showed.
- Fix: board LINE_EVERY 6 s (test "line count refreshes within 8 s", break-tested). ClosingScores.gs v1.14: line cache 3 s.
  DEPLOYED 12/1 11:37 AM via Chrome "Browser 1" (macOS): live file was = previous main (line lengths; only emoji UTF-16
  differences), Monaco model swapped to main 84cf4c9, saved, deployment AKfycbw9… → @17 (same URL). Live a=line/stats/config
  checked OK afterwards. Open: confirm on the ViewBoard next Ninja day; if it still
  misses, check the viewboard's build (☰ menu) and the Network calls to a=line.

## 12/1/2026: big pass-off line card on the Ninja slides (build 2.34.0)
- Mat: QR/progress much smaller, queue + passed much larger. Chose numbers only (no names; boardLine_ returns counts only)
  and removing the red Band Ninja picture.
- Slides (all three): new nj8/nj7/nj6_linecard (copy of the top-left card) at x 67.5–97%, y 16.7–68% + nj*_linehead
  ("PASS-OFF LINE" / "Join the line in the Band Ninja Dojo."). QR card (p3_i10 / _0_10 / _0_25) moved to y 70.7–90.7%, QR
  image 16.7% high at its left, "SCAN TO VIEW…" text to its right (middle-aligned). Deleted the silhouettes (_0_81/80/79) and
  the red picture (_1_3, _0_13, _0_28).
- Board: #linePill is now a 2-column grid of big numbers placed inside that card (linePlace: x 67.5%, w 29.5%, y 28.5%,
  h 37%, font 20% of slide height); .bump animation when a number changes. stats().line = "3 WAITING 12 PASSED TODAY".
  Still Ninja-only (not Club), still needs closingUrl. Tests: "pass-off line card (Ninja only)", "welcome stats + line count".

## 12/1/2026: Modern Band Club slide (build 2.33.0)
- Mat: IF days have clubs 9:09–9:49 (between 2nd and 3rd); his club is Modern Band (guitar, bass, drumset, keyboard basics).
  Chose: Club slide every IF day (follows the IF day to Thursday), same as Ninja at the end (countdown → pack-up at 9:43, no
  jobs/scores), one slide every time with a "No clubs today?" strip, content = 4 stations + expectations + no-club line.
- Slide `club_mb` in the Band_Ninja_Day deck (last slide), made by duplicating p3 (same header/gold line height, so season
  BAND_GEO.ninja and the countdown placement fit). Elements cl_title, cl_head, cl_b_gtr/bass/drum/keys, cl_s_* (today boxes),
  cl_rules(+bar), cl_noclub(+bar). Text has no "6th/7th/8th Grade", so NinjaGoals.gs skips it.
- Board: settings.club "09:09-09:49" (blank = off; Board Settings "Club time" overrides), clubSlide "club_mb", clubLink1/2.
  CLUB = "Club" pseudo-block; daySched(type) = class schedule + Club on IF days, used by scheduleState, packCheck (+after-bell
  nextStart), ninjaCd, __board.state().sched/inClass. jobsTodayBlocks/jobsDefaultBlock/testStartUrl still use settings.schedules.
- show(): shownClub; shownNinja is also true for Club (so every "!shownNinja" agenda extra stays off; deck = Ninja deck).
  Excluded explicitly: line pill, slide jobs card, scoreboard/scoresLoad. body.on-club hides 📖 Book + 🌍 Map, shows .btnClub.
  __board.shown() → key null on Club (ptest/rtap ignore it), slideKey = "Club" (season.js header effects before the bell).
- Club links: "Label | Drive link" → Drive /preview in the #book viewer (Slides links → /embed). Remote clears them when the
  rows are blank. Rows added to Board Settings (27–29) with labels and no links yet.
- Mat sent two files: Little Kids Rock "Guitar Resources" PDF (20 MB, 53 pages, LKR Teacher Manual guitar section) and
  LKR_Guitar_Only.pptx (172 MB, 29 slides, ~150 MB of embedded audio/video). Not in his Drive; too big for the connector. NOT
  put in the repo (public; copyrighted). Open: Mat uploads both to Drive, shares by link, pastes links into Club link 1/2. The
  pptx's videos won't play in Drive's preview (needs PowerPoint, or the videos uploaded to Drive separately).
- Tests: smoke.py IF club cases + "Club slide: deck, countdown, links, pack-up" + "Club slide off". "IF block (planning)" moved
  to 8:45 (9:30 is Club now).

## 12/1/2026: Band Ninja pack-up countdown (build 2.32.0)
- Mat chose: big countdown at the header's right end + pass-off line pill moved under it; red + pulse the last 2 minutes.
- #ninjaCd / ninjaCdTick() (every 1 s, after packCheck): shown when shownNinja && a block is on screen && packMinutes > 0 && the
  on-screen block (shownKey) is in its schedule window today (from start − leadMinutes − 1 to end). Counts to end − packMinutes;
  hides at 0 (pack-up screen/pill takes over). Manual block override outside its time = hidden. NC_WARN = 2 min → .warn.
- Placement like linePlace (letterboxed 16:9): top 5.8% of slide height (translateY −50%), right 3%, font 7% sh. Title
  "Nth Grade Band Ninja Day" (36 pt) ends ≈53% of width, countdown ≈77–97%.
- #linePill now centered on the gold line (932688/6858000 = 13.6%, translateY −50%), font 2.2% sh (was 3% top, 2.6%). It
  overlaps the right QR panel's top edge by ~0.5% (looks like a tab on the line).
- Test: smoke.py "Band Ninja pack-up countdown" (window.__ninjaCd()). Screenshot check used the real p3 slide exported as PDF.
- Open: not seen on the ViewBoard yet (check size/legibility from the back of the room).

## 11/20/2026 morning: Articulation / Dynamics of the day (build 2.31.0 + trainer 2.3.0)
- Mat chose: a board button + full-screen overlay (slides untouched); articulation and dynamics alternate by school day; difficulty
  by class; one example per class level per day. When asked about pitch on a shared staff, he chose single pitch for every class
  (concert F on the middle line). Scales on the board would show concert pitch, which is wrong for transposing instruments.
- Board: #btnArtic (shown with body.can-rhythm, so agenda slides only, not Ninja) → #adView (z 34) iframe
  `../articulation-dynamics/index.html?board=1&mode=&lvl=&seed=<ymd>|<lvl>` (same origin on GitHub Pages).
  - AD_LEVEL: 1st 8th, 3rd/4th 7th, 6th 6int, 7th 6beg.
  - adMode(): weekdays since Mon 8/3/2026, even = art, odd = dyn. Uses now(), so ?test= works.
  - The same src stays loaded when reopened. Class change (adSync from show()) closes it and unloads, which stops sound.
  - Closes on the trainer's {artDyn:"close"} message or Esc.
- Trainer side (artificialfear/articulation-dynamics 2.3.0): board mode, LEVELS, the seeded examples, and a hidden "neutral" instrument.
  - It must keep working on the ViewBoard's Chrome ~87 and old emoji font (🎚 showed as a box, so Dynamics uses 🔊).
- Tests: smoke "articulation / dynamics of the day" uses a stub trainer page; break-checked (no close at class change). 67/67,
  plus all other suites green. Checked against the real trainer by serving both repos side by side.
- Not tried on the real ViewBoard yet: check the sound and that the trainer loads.
- 2.31.1 (Mat): adSrc adds `&delay=<settings.audioDelay>` (when > 0). The trainer (2.4.5) delays its cursor and highlights, not the sound.
  Changing the delay changes the src, so the next open reloads the trainer. Since trainer 2.4.4 the board plays Synth (octaves), so no samples load.

## 11/19/2026 evening: season effects in the slide header band, before the bell (build 2.30.0)
- Mat chose: before class only, header band only, own "Slide animation" row, no color change to the slide.
- season.js bandSync(): #slideFx (inside #agenda, z 4, under #tapCatch; pointer-events none; overflow hidden + bottom mask fade)
  placed over the letterboxed 16:9 slide like SJ_GEO; height = gold-line top (BAND_GEO reg 731520/5143500, ninja 932688/6858000;
  if the header/rule moves in either deck, update BAND_GEO). On = season has BAND layers (not "none") + slideFx not Off + on-agenda
  + beforeBell(shown block's start). Fades 2 s at the bell, particles removed after 2.5 s. Rise/fall pieces are band-tall spans
  (bandRise/bandFall % keyframes). show() calls seasonBandSync; sync every 5 s. settings.slideFx ← row "Slide animation".
- Tests: season_test (beforeBell, switches), season_smoke 31 (15 slide checks; 4 break-checks: runs past bell, ninja height,
  no clip, row ignored). Full suite green.

## 11/18/2026 11 PM: welcome drifting notes + seasonal themes (build 2.29.0) + Dojo Rhythm Practice button (Dojo v82)
- season.js: pick(date, settings) → none/fall/halloween/holidays/winter/concert (Auto by calendar; concert date beats season;
  forced theme / Off beat concerts). Particles = spans in #wxFx (rise/fall/flit/twinkle keyframes, translate3d only, negative
  delays); palettes are variables on #welcome.s-<theme> (never :root) so overlays keep --accent. seasonSync() runs after a=config.
- Board Settings rows "Seasonal theme" / "Concert dates" / "Welcome animation" → settings.season / concerts / welcomeFx; reset to
  "" when the row is gone (same list as perc/stage). Tests: season_test.js, season_smoke.py (16, 4 break-checks); old_browser_test
  also scans season.js emoji. lunch_smoke "opens with countdown" flaked once under load (passes alone, also on main).
- Dojo (Band Ninja Tracker 2026-2027 bound project 1o5SUv7QKTAqVlGt0HmWI20IyYpfCwWoPTu0qaTboi7rgrXZZJWpJZnIK, NOT the 5 same-named
  copies): rhythmPracticeUrl_(record.block) above buildArcadePanelHtml_; "🥁 RHYTHM PRACTICE" pushed into the Arcade tab links.
  record.block is "1st Block" etc. (the doc's '1st' keys would have sent everyone to 7th) → maps by block number; unknown = no lvl.
  Deployed v82 on AKfycby6Jxj… (same URL). Not in a repo.

## 11/18/2026 10:30 PM: playing test make-ups (build 2.28.0 + ClosingScores v1.13, deployed @16, live hash = main; live a=ptest 6th → makeup Technique Builder 3 (#9) 11/17)
- A 6th grader's make-up on 11/18 saved as "Playing test"; I renamed that row (Playing Tests D82) to "Technique Builder 3 (#9)".
- a=ptest returns makeup {test, date} = block's latest non-generic test before today, ≤30 days (boardPtMakeup_). ptest.js
  testText: slide name (not generic) → typed menu text → makeup → "Playing test"; makeupNote() labels board (#ptTestH) + remote.
  active() still only follows the slide/menu. ptest_smoke 36, ptest_gs_test (both break-checked).

## 11/17/2026 10:30 PM: AgendaFill v1.2 (warm-ups + Work Session fit), deployed @15, live hash = main
- Board Settings rows 18–22 "Warm-up <block>" (row 17 left blank). Work Session text boxes resized (y 1938528, h 1371600 = the card;
  scaleX 1.7221 except 1st Block 1.2497 next to its QR). Line spacing 92% set via Slides API (Apps Script setLineSpacing throws);
  if the boxes are ever rebuilt, set it again or the 4th item may spill. Ran agendaFillTomorrow at 10:30 PM: 11/18 is on the slides.
- Not done: the closing table can't get shorter by API (its height is cell padding, not the 20 pt min row height).

## 11/17/2026 late: passport test fix (live = build 2.27.1)
- smoke "map: class passport" failed since 11/17: fixture stamp dated 2026-11-10 + real clock → NEW expired. Pinned with
  page.clock.set_fixed_time; map NEW cutoff now local date (was UTC). smoke.py 66 checks (UTC bug break-checked).
  Watch for other tests that use fixed dates with the real clock.

## 11/17/2026 evening: hide the slide jobs card (live = build 2.27.0)
- Tap the card (not a name) → sjHid[block + date] → #slideJobs.min (transparent, pointer-events none, only .sj-tab "🥁 JOBS").
  Tab brings it back; in memory only (a reload shows the card again). perc_smoke.py 102 checks (hide break-checked).

## 11/17/2026 afternoon: playing tests 1–5 (build 2.26.0 + ClosingScores v1.12), DEPLOYED (Hub v93, ClosingScores v1.12 @14, build 2.26.0 on main)
- Mat: "no way to earn an A without a perfect score". Remote: 5 Exceeds · 4 Strong · 3 Meets · 2 Approaching · 1 Beginning; board sends
  sc=5; ClosingScores v1.12 writes "Playing Tests" column H "Out Of" (no sc = 4, so an older board still saves 1–4). Raven Band Hub v93
  grades each score with its own table (old 1–4 scores keep their percent). Deploy: Hub first, then ClosingScores (clasp, deployment
  AKfycbw9Th… same URL), then push main. Tests: ptest_gs_test.js (Out Of, header added to an old tab), ptest_smoke.py 31 (break-checked).

## 11/17/2026 12:50: Playing Test name fix (ClosingScores v1.11, deployed @13, live hash = main)
- Mat: the Playing Test screen said "Today". The 6th/7th REMINDERS box read "Playing Test Today" and was found before the
  WORK SESSION line "Playing Test: Technique Builder 3 (#9)". boardPtestText_ now reads WORK SESSION first and skips lines whose
  rest is only a day word (PT_WHEN_). Checked live: 6th → "Technique Builder 3 (#9)", 7th → "Warm Up Set #1 (Interval Practice)".

## 11/17/2026 midday: jobs on the slide + absent swaps (live = build 2.25.0)
- Mat turned the spoken names off (Board Settings "Say job names" = No; the Amy clips stay in Drive, loaded but unused).
- Mat chose: board-drawn card on the slide (not names written into the decks), absent = next in line, absent student goes next class.
- #slideJobs / slideJobsPaint(): SJ_GEO in slide EMU (Daily deck DID YOU KNOW? box h*_2/rv*_factbar; Ninja deck under p*_i8).
  If the slide layouts are ever rebuilt, update SJ_GEO. Two-tap swap on the card; one tap + Undo on the check screens.
- perc.owe[jobKey] = absent students owed a turn (go first next day); rec.subs = swaps today (Undo). tests/perc_smoke.py 97 checks
  (owed turn + two-tap confirm break-checked).

## 11/17/2026: AI voice for job names (live = build 2.24.0)
- Mat chose voice Amy (Piper en_US-amy-low; models download from github.com/rhasspy/piper releases v0.0.2, Hugging Face is
  blocked here), a private Drive folder, and the whole roster (Board Settings perc + stage lists = 133 names, matches the Tracker).
- Drive folder "Agenda Board Voices (private - student names)" id 1GwFK_zPbUZL4e6O4MUzWHqDf4OSa1AI9 (inherited sharing off,
  owner only): agenda-voices.json (CLOSING.VOICES_ID 1kAZYFWl3nPqLUzw0Fs0flA5AWpLupmm8), voice-names.txt, voice-say-as.txt.
- To redo/add names: download voice-names.txt + voice-say-as.txt, `pip install piper-tts --break-system-packages`, get the amy
  model, run tools/voice/make-voices.py, then UPDATE the same Drive file (keep the id) — the board picks it up within 6 h / on reload.
  Say-as uses raw espeak phonemes in [[ ]]; plain hyphenated respellings stress every syllable.
- ClosingScores.gs v1.10 adds a=voices[&have=] (returns the file as-is, or {same:true}). No new permissions (DriveApp already used).
  Deployed @12 (same URL) via Chrome "Browser 1" (macOS); live hash = main; live a=voices returned 138 clips, have= → same.
- Never commit names, clips or the bundle. tests use tests/fixtures/voice-beep.mp3 + fake names. perc_smoke.py 77 checks (voice break-checked).

## 11/17/2026 morning wrap-up (live = build 2.23.0)
- 2.22.2: the job rows were unstyled on the ViewBoard because the CSS used :is() (board browser ≈ Chrome 87). tests/old_browser_test.js
  now blocks :is/:where/:has, the aspect-ratio property, @container, color-mix and too-new emoji in index.html.
- 2.22.3 + 2.23.0: pack-up with jobs = compact; wide screens (min-aspect-ratio 3/2) put steps and jobs side by side; jobs callout
  11 s in (pulse + chime + speechSynthesis of the names; Board Settings "Say job names" = No turns the voice off).
- tests/perc_smoke.py: 68 checks (callout break-checked).

## 11/17/2026 later: Stage Managers after the bell (live = build 2.22.0)
- Mat: 🪑 showed a blank box on the ViewBoard (→ 🎬); couldn't finish checking before it closed (→ 🥁 Jobs button + chips);
  Stage Managers should stay a few seconds after class leaves (→ JOBS.after: checked in an after-bell screen, ❌ = Effort 3 → 2
  via jobEffortCap, works with the scoreboard closed). Emoji rule: stick to old (≤ Unicode 9) emoji on the board.
- tests/perc_smoke.py 50 checks, break-checked (after-class Effort drop).

## 11/17/2026: class jobs on Band Ninja days (live = build 2.21.0)
- Mat chose: on Ninja days a Class jobs check screen replaces the scoreboard; a ❌ caps Effort at 2 at that block's next
  regular rehearsal (one rehearsal only). tests/perc_smoke.py now 43 checks (carry-over break-checked).

## 11/16/2026 evening: slide text sizes (no board build change)
- Closing tables on all 5 block slides: score cells set to 12 pt bold Lato = same as the Effort/Performance/Attitude labels
  (were 10 pt Arial). ClosingScores keeps each cell's style on write, so no script change was needed.
- Focus Wall boxes overflowed (7th Block worst). Text set to 11 pt (7th 10.5 pt) via the Slides connector, checked in a PDF
  export. AgendaFill.gs v1.1 now sizes the Focus Wall text to fit (12 pt down to 9 pt, calibrated on the real 245 x 148 pt
  boxes) whenever it changes the wording. Saved in the project + web app deployment @11 (same URL), live = main by SHA-256.

## 11/16/2026 (later): Stage Managers (live = build 2.20.0)
- Mat tested the percussion check in 7th Block: worked well. Added Stage Managers: 2 a day, all five blocks, every
  non-percussionist in roster order (Board Settings rows 11-15), a ❌ caps Effort at 2 like percussion. Code = JOBS (class jobs).
- Tests: tests/perc_smoke.py (33), break-checked (Stage Managers ❌ alone must keep Effort 3 off).

## 11/16/2026: Percussion check (live = build 2.19.0)
- Mat's choices: percussion in 1st, 4th, 6th, 7th; two captains a day taking turns in order; names "First L." on the board;
  Mat confirms (board; the closing scoreboard); a miss caps Effort at 2 (same idea as the pencil check).
- Lists live in Board Settings rows "Percussion <block>" (filled from the Band Ninja Tracker Instrument column on 11/16; Mat edits
  them when rosters change). Board-only state in localStorage agendaBoard.perc, no Apps Script change (Chrome was offline).
  Possible later: log answers to a sheet tab / roster from the Tracker automatically (needs a ClosingScores.gs deploy), a
  ✅/❌ on the Playing Test remote.
- Tests: python3 tests/perc_smoke.py (25), break-checked (Effort drop, rotation).

## 11/16/2026: build 2.18.0 = tap the Tap along QR → full-screen QR (#rtQrBig in rtap.js, state().qrBig). 2.17.1 = iPad zoom fix for tap.html + practice.html (nozoom.js; NoZoom.pad(el) on any new tap pad)

## Session of 11/14/2026 (live = build 2.17.0) — read this first
- 2.14.0 Lunch & Learn turns on by itself Mon/Wed/Thu/Fri (both grades); Board Settings row "Lunch & Learn days" changes the
  days (added to the sheet: "Mon, Wed, Thu, Fri"); ☰ switches still override today only. Sheet's 7th row says 12:15-12:40.
- 2.15.0 Tap along: students' screens show the board's rhythm (picture from rhythm-pictures/, moving line, counts only while
  the board shows them). Board → device `rhythm` message. 2.17.0 also fixed a 2.15.0 slip: every tap redrew the rhythm box.
- 2.16.0 practice.html = solo Rhythm Practice (Level/Time/🎲, tempo, counts, line, 🔊 Hear it, ▶ Tap it scored with problem
  spots, best per rhythm on the device). `?lvl=6beg|6int|7th|8th&m=4-4&r=…&duo=1`. Dojo button NOT deployed yet (needs Chrome):
  code + block→level map in apps-script/DOJO_PRACTICE_BUTTON.md.
- 2.17.0 two-part rhythms: tools/rhythm/gen-duo.js (seed 20261114; gen.js now exports its tables, its own pool reproduced byte
  for byte) → rhythm-duos/ (624 PNGs) + rhythm-duos.json (312 pairs, 24 per level+meter; lines {m, b:[bytes], p:[counts1, counts2]}).
  Parts are laid out together (same moment = same x, ≤0.45% apart), never both resting, ≥35% of attacks in one part only; busy
  7th/8th 4/4 pairs are drawn smaller (DUO_SCALES) and come from the lighter half of the pool. Board: 👥 2-part in the picker
  row (Level/Time/🎲 stay two-part), parts stacked in #rDuo, one line through both (RhythmTime.mergeTimelines), Hear: Both /
  Part 1 / Part 2 (Part 2 = lower woodblock). Tap along: devices pick "I'm playing Part 1/2" (rtap.part), results carry pt,
  problem spots per part (heat.hit / hit2). Practice: 👥 2-part, you tap your part while the other plays on the woodblock.
- Not tried in class yet: all of 2.15–2.17 (plus the older Hear it / ladder / problem spots / leaderboard).
- Tests: node tests/*_test.js (new rhythm_duos_test.js); python3 tests/smoke.py (65), rtap_smoke.py (50), ptest_smoke.py (29),
  lunch_smoke.py (45), practice_smoke.py (41). All break-checked.

## Latest board session (11/12–11/13/2026, live = build 2.13.0) — read this first
- Bump BUILD (index.html) + version.json + every ?v= tag together; open boards reload within 5 min. Student tap.html does NOT
  self-update (students reload). Workspace shell can't reach github.io: check the live site via Chrome. Pushes sometimes need retries.
- Lunch & Learn (2.6.0, lunch.js): ☰ switches 8th/7th, today only; Board Settings rows "Lunch & Learn 8th/7th" (11:15-11:40,
  12:15-12:35) override times; pack-up 5 min before the end; waits while a block is in session.
- Rhythm view: rhythmtime.js timeline; moving line (switch "〰 Moving line", agendaBoard.metro.line); metronome stops after the
  rhythm (metro.stopAt); 🔈 Speaker delay (settings.audioDelay, Mat's ViewBoard is set, works); 🎲 New rhythm + Level/Time pickers
  (practice picture over the slide's card, slide never changed: 3rd+4th share the 7th rhythm); 🔊 Hear it; 🪜 Speed ladder.
- Tap along (rtap.js + tap.html, PeerJS "ravenband-rtap-v1-CODE"): Mat's choices: Chromebooks + iPads, pick name, Top 5 + class
  average, NOT saved. Works in class (2.9.1 scoreAligned fixed a 47% cap). Big 5 s leaderboard (#rtBig), problem-spot colors,
  ranking pct → Perfect count → accuracy (`a` ms), exact ties share a place.
- Closing score numbers enlarged (2.12.1).
- Not yet tried in class: Hear it sound, speed ladder, problem spots, big leaderboard. On 4:3 the shrunken tap card can cover the
  end of the title. smoke "world map" check failed once then passed (flaky).
- Offered, not chosen: auto-on Lunch & Learn weekdays; pause between ladder passes for the big leaderboard; New rhythm that
  replaces the slide's rhythm (Daily Slides script); counts fade-out, solo practice from the Dojo, rhythm on student screens, two-part rhythms.
- Tests: node tests/*_test.js; python3 tests/smoke.py (65), tests/rtap_smoke.py (29), tests/ptest_smoke.py (29), tests/lunch_smoke.py (27).
  Details per version: CHANGELOG.md.

## Agenda fill from the lesson plan (11/12/2026, Mat; live)
- New apps-script/AgendaFill.gs v1.0 + ClosingScores.gs v1.9 in "Class Agenda – Daily Slide Updater"; web app deployment
  AKfycbw9… now @10 (same URL). Live ClosingScores was checked = main by SHA-256 before the swap. setupAgendaFill run:
  daily ~5:40 AM trigger agendaFillDaily (skips weekends). No new permissions.
- Lesson Plan Generator (school account, repo artificialfear/lesson-plan-generator, Agenda.js) POSTs {k, a:'planPut', weekOf,
  today, days:[{date, blocks:{'1st':[lines]}}], focus:{'1st':{learning, why, success}}} on turn-in (today:false) and on its
  "Send to agenda" button (today:true = fill today now). Stored in Content Pool tabs "Agenda Plan" (Date | Block | Work
  Session | Sent) and "Agenda Focus" (Week Of | Block | Learning | Why | Success | Sent); Mat may edit future rows there.
- Fill: WORK SESSION body replaced under the heading (setText keeps the first item's font + bullets; re-fetch getText()
  after every edit, old ranges go stale); 16 pt, shrinks to 12 if the estimate says it won't fit. FOCUS WALL: only text
  after "Learning:"/"Why:"/"Success:"; blank values leave the line. No row for a day/block = slide untouched.
- Matcher: a concert piece also matches as "Title (mm. 5-20)" / "Repertoire: Title" (core match), so short titles like Joy
  still count from generator lines.
- Checked on real Slides with agendaTryOnCopy (copy trashed): bullets/list kept, Lato, bold gold labels kept; 4 items → 14 pt.
- Mat's choices: Focus Wall weekly per class, 3rd+4th share; Band Ninja days write "Band Ninja: individual practice/pass-offs";
  Opening untouched (rhythm). First real POST not yet exercised (Mat's next turn-in / Send to agenda).
- Tests: node tests/agenda_fill_test.js (break-checked: matcher, stale range, blank focus).

## Session of 11/10/2026 (evening)
- All live (CHANGELOG 2.1.0 / 2.2.0 / 2.2.1). Apps Script "Class Agenda – Daily Slide Updater"
  (1tptuE3iTnOfA3KI-tAFGK6qCTdEKTFgWh6OiK6WpGoKXvKDLe9tdj_TG: Code.js v2.4, ClosingScores.js v1.5, NinjaGoals.js), web app
  deployment AKfycbw9ThMFeLqxlurKz10_5gzwpOrfmoh2BhsYYksPOsESJ_htNiobf-u4xcMO1zuqbek-CA @6. Content Pool sheet
  1GeHtIMEPq2RIuceFiaXBoGpsz9tYpx442Q7AbzYp79E.
- Rhythm "Show counts": 780 v2 pictures in Drive "Daily Rhythms" (181GxPLTX7enqYu9zmF_XSYkOefgAcBjx; old ones in its
  "Old rhythm pictures" subfolder); rhythm-counts.json at the site root; counts show only when the picture's Drive size
  matches the file's `b`. Generator tools/rhythm (seeded 20261104). Style (Mat): 1 e + a; 6/8 = 1–6; rests in (); held beats dim.
- World map (map/index.html, #btnMap): TOE Book 1 — 71 songs, 20 composers, 58 countries, 14 instruments; modes songs /
  instruments / composer timeline / Mystery Country. Mat edits content in Content Pool tabs Map Songs / Map Composers /
  Map Countries (a=map, cached 60 s); built-in fallback map/data.json from tools/map/make_data.py. Mat's choices: TOE Book 1
  only; music countries + ~40 more; all extras; editable sheet tabs.
- Pack-up step 4 on Band Ninja days: "Have a seat and be ready for class change" (no rehearsal scores).
- NinjaGoals.gs installed in the Daily Slides project.
- Constraints: never publish the closing link/key in this public repo; CDNs are blocked in the container, so d3 / topojson /
  world-atlas are vendored in map/; Apps Script uploads go through Mat's Chrome (the container can't reach script.google.com).
- **2.2.2 map name check (11/10 evening, Mat chose "flag it in the sheet, not on the map"):** map/index.html ALIAS_LIST
  (display spellings → map names, e.g. "Dominican Republic" → "Dominican Rep."), countryName trims, fixCountry also matches
  any case/spacing/accents of a map name (NORMNAME) after the map loads; songs/composers/countries re-resolved at start;
  names still unplaced → window.__map.unmatched + console.warn only (no UI). tools/map/names.js = map names + ALIAS_LIST
  keys (224) → Content Pool hidden tab **Map Names** (sheetId 812345605, A2:A225, written via connector 11/10). Data
  validation ONE_OF_RANGE 'Map Names'!$A$2:$A$300, strict false (warning only), no dropdown, on Map Songs D2:D200,
  Map Composers E2:E100, Map Countries A2:A250, with a help note. **If ALIAS_LIST changes: rerun names.js and re-paste.**
  Tests: smoke 'map country names' + 'map: every Map Names name lands' (48/48).
- Known issues: remote branch "world-map" failed to delete (harmless). Sheet validation may be case-sensitive: a
  lower-case "japan" could get a red corner even though the map accepts it (harmless; retype with capitals).
- Next: nothing pending; wait for Mat's feedback from class use.

Schedule-aware agenda display for Mat's band room ViewSonic viewboard. Leave it open full-screen in the board's built-in browser; it shows the right block's slide from the **Daily Rehearsal (All Band Classes)** Google Slides deck and a Raven Band welcome screen with a clock the rest of the day.

Live URL (once Pages is on): https://artificialfear.github.io/agenda-board/

## 2.7.0 Rhythm moving line (11/13, Mat; live)
- rhythmtime.js (window.RhythmTime / Node module): rhythmTimeline(counts, meter) → {beats, length, points[{x,t,kind,label}],
  onsets, end}; xAt(tl, t); countAt(tl, t). index.html: metroStart remembers t0/off/spb; metroDraw → playDraw(clicks since the
  downbeat after the count-off) moves #rPlay inside #rView and marks the count span .now. Once per Count off.

## 2.9.0 Speaker delay (11/13, Mat; live)
- settings.audioDelay (ms, this board only). delaySec(); metroDraw shifts every visual by it; rtapStart t0 uses it instead of
  outputLatency when set. Tap test: dly {test, clicks (perf ms the click left), taps}. Tests: smoke "speaker delay …" (2).

## 2.8.0 Tap along (11/13, Mat; live, works on the school network)
- rtap.js (board card + RTAP.score / RTAP.calibrate, also loaded by tap.html for scoring) + tap.html (student page).
  Mat's choices 11/13: school Chromebooks + iPads; pick name from the roster; board shows Top 5 + class average; not saved.
- Round message: {t0 (board performance.now ms of 1st count-off click, incl. outputLatency), spb ms, off clicks, onsets (clicks),
  length}. Device: board time − ping offset; count-off taps → delay (median, ±min(300, 0.45 spb)); scores itself; sends result.
- Risk: school Wi-Fi blocking WebRTC/PeerJS for student Chromebooks. First real test = one Chromebook.
- Tests: node tests/rtap_test.js; python3 tests/rtap_smoke.py (board + 2 students over ?peerfake=1).

## 2.6.0 Lunch & Learn (11/12, Mat; live)
- lunch.js (board module; uses __board now/ymd/settings/state/chime). ☰ switches "🥪 Lunch & Learn · 8th grade / 7th grade", today
  only (agendaBoard.lunchOn). Times 8th 11:15–11:40, 7th 12:15–12:35; Content Pool → Board Settings rows "Lunch & Learn 8th/7th"
  (start-end) override (REMOTE_SETTINGS ll8/ll7). Countdown + 3 rules → pack-up 5 min before the end (chime, flash, 4 steps) →
  "Time for Brain Break!" 2 min → closed. Waits while a block is in session (IF day 4th → 11:17). Rules/steps text in RULES/STEPS.
- Tests: python3 tests/lunch_smoke.py (27). Possible next: automatic weekdays if Mat settles on fixed Lunch & Learn days.

## 2.5.0 Playing Test day (11/12, Mat; live)
- ptest.js (board module, uses window.__board from index.html: call/settings/now/ymd/shown/test) + ptnet.js (PeerJS wrapper,
  lazy-loads lib/peerjs.min.js + lib/qrcode.js from Grudgeball; ?peerfake=1 = BroadcastChannel stand-in for tests) + remote.html.
- On: slide line "Playing Test: …" (server a=ptest, cached 60 s) or menu switch (localStorage agendaBoard.ptOn {date,on,text}).
  State per block per day: agendaBoard.pt.<date>.<block> {now, deck, played, absent, later, scores, hist, rot}.
  Score queue: agendaBoard.ptQueue → a=ptscore (retry 20 s). Remote code per day: agendaBoard.ptCode; peer id ravenband-ptest-v1-CODE.
- PIN: Board Settings row "Playing Test PIN" (set to a random 4 digits 11/12; Mat can change it) → settings.ptPin via a=config.
  A remote without the PIN gets nothing and can't act (tested).
- Mat's choices 11/12: slide line + menu; Now playing + On deck; played off the wheel, absent, "later", kept on reload;
  1–4 rubric; scores in a "Playing Tests" tab of the Content Pool sheet; scores only on the remote.
- Tests: node tests/ptest_gs_test.js; python3 tests/ptest_smoke.py (25 checks, board + remote end to end).

## 2.4.0 Book 2 (11/11, Mat sent the Book 2 PDF; live)
- Map Songs column N "Book" ("2" = Book 2, blank = Book 1); rows 83–154 = Book 2 (numbers, plus Ens./Band/Solo pieces);
  Map Composers rows 32–45 new. Server ClosingScores v1.7 deployed @8 via Chrome (same deployment): CLOSING.BOOK_DEFAULT
  {'1st':'2', others '1'}, boardBookOf_, keys "2-n". Map: isBook2 / songNo / showSet "book2"; findSong("2-72").
- No Book 2 passport backfill for 1st Block (Mat: "used book 2 only a little"); it fills as the slides are logged.
- Tests: passport_gs_test.js Book 2 cases, smoke "map: Book 2" (both sabotage-checked).

## 2.3.0 map: today's music, concert music, passport, team game (11/10 night, Mat: "implement all")
- **Server = ClosingScores.gs v1.6, deployed @7 via Chrome** (clasp sign-in is blocked from the session; Monaco model swap after
  checking live = main by SHA-256). setupMapPassport was run: weekday trigger boardPlayedDaily (~3 PM) + 187 "start" rows.
  boardPlayedDaily was run once 11/10 11:33 PM and logged exactly the slides' music (1st Cartoon Christmas + Joy, 3rd/4th Abundant Joy,
  6th Snowstorm + Synergy March, 7th The Dreidel Song; Technique Builder / Foundations ignored).
- Matching rules (boardMatchSongs_): Book 1 numbers (#72, #70-71, #72, 73) and titles only on lines saying ToE / Tradition / Book 1, only
  for CLOSING.BOOK1_BLOCKS (3rd, 4th, 6th, 7th; 8th grade is in Book 2). Concert pieces = Map Songs rows Book # "Concert", filtered by
  Ensemble = CLOSING.BLOCK_BANDS[block]; whole-line match, or contained for titles of 8+ letters ("Joy" never matches "Abundant Joy").
  Mat types "book, pg., song #" (11/10). Page-only lines are NOT matched: the book PDF's text has no reliable page breaks.
- Passport start (Mat 11/10): 1st all of Book 1; 3rd/4th through #80; 6th/7th through The Dreidel Song (CLOSING.PASSPORT_START).
- Content Pool sheet: Map Songs has 10 "Concert" rows (Winter Concert 12/9/26, researched) + new columns L Ensemble, M Check;
  Map Composers 10 new composers + M Check; tab "Map Played" (Date | Block | Song | Book # | Country | How). **Mat to review the
  Check notes**: "A Cartoon Christmas" is arranged by Michael Story (his Program/Song Ideas say Sweeney); composers missing in his
  sheets for Abundant Joy (Adrian B. Sims), Star Taker (Laura Estes), Turbo Rock (Michael Sweeney).
- Board: mapTodayFetch (a=today on each class's agenda, again every 10 min) → #btnMap gold "🌍 Today's music (n)"; mapOpen sends
  {mapShow: {block, today}} (first load: map/?block=&today=a|b). Not on Band Ninja days (no agenda extras then).
- Map: showSet all/book/concert (#setBar in the legend), concert badges green; mode "passport" (#passPanel, a=passport, 60 s, block
  remembered in agendaMap.passBlock, stamped = .land.stamp, others grey); Mystery teams (#mTeams, 2-4 teams, 4/3/2/1 points, scores per day in
  agendaMap.teams); badges spiral apart (≥34 px) with a lead line + 24 px hit circle; timeline x = 40% years + 60% composer order,
  last names (initial if two share one). __map.show / passport / teams / set / badges = test hooks.
- Tests: tests/passport_gs_test.js (node); smoke 'map: concert, links, today', 'map: class passport', 'map: mystery teams',
  "board: today's music button"; smoke now counts its own checks (54).
- Later, if wanted: Book 2 songs for 8th grade (Mat offered the PDF); a timer for team rounds.

## How it works
- Single `index.html`, no build step, no external libraries.
- Deck: `1GVCu1ReJy-BPLXHb7omH8ijtz_c-XRWcftUtRguLMjY` (owned by Mat's personal Gmail, published to web with auto-republish).
- Each block's slide is loaded in an iframe: `/presentation/d/<deck>/embed?start=false&loop=false&rm=minimal&slide=id.<slideId>`. Verified 2026-11-06 in Chrome that the 3rd Block slide loads correctly this way.
- The iframe reloads at every block change and every `refreshMinutes` (default 5) so deck edits show up. Google's auto-republish can itself lag a few minutes.
- Agenda appears `leadMinutes` (default 3) before a block starts, but never before the previous block has ended (3rd→4th and 6th→7th are only ~1 min apart).
- Outside band blocks (before school, 2nd, IF, lunch/5th, after school, weekends): welcome screen with clock, date, IF Day label, and "Next up".

## Schedules (from Mat's sub plan templates, Oct 2026)
| Block | Regular | IF day |
|---|---|---|
| 1st | 7:45–8:36 | 7:45–8:25 |
| 3rd | 9:29–10:20 | 9:51–10:33 |
| 4th | 10:21–11:13 | 10:35–11:17 |
| 6th | 12:54–1:45 | 12:49–1:37 |
| 7th | 1:46–2:30 | 1:39–2:27 |

IF day is Tuesday in fall 2026, Thursday next semester. The switch date is a setting (`switchDate`), blank by default — **open item: Mat needs to set the semester 2 start date.**

## Band Ninja Day (1.2.0, Mat 11/6)
- Mat runs Band Ninja pass-off days on IF days (shorter blocks). Deck "Band_Ninja_Day" `1HLmyd7srbW3C_vkgyAofsAeZ3T4afLs5PmqXTEIKIYU` (personal Gmail): slide p3 = 8th grade, p2 = 7th, p1 = 6th.
- `ninjaBlocks` maps blocks to those slides; `ninjaOnIf` (default true) turns it on every IF day; localStorage `agendaBoard.ninja` {date, on} is the menu's one-day override (any day type).
- IF bell times still come from the IF schedule; only the deck/slide changes.
- The board's embed URL needs anyone-with-link viewing (on since 11/6); Publish to web alone isn't enough.
- Restyled to the Raven look 11/6 (backup copy `1XcNmKWwvx3hh7nYQm2o-j08TmscaMnuyJePIf2nO5Lc`). The goal box has alt-text title `ninja:goal`.
- `apps-script/NinjaGoals.gs` (copy kept here) goes in the Daily Slides Apps Script project as its own file: every morning it puts this quarter's target from Progress Charts → Pass-Off Targets (grade from the slide title) and "Due <quarter end − 5 days, back to Friday on weekends>" into that box. Setup = run `setupNinjaGoalsTrigger` once.

## Slide IDs
1st `h6417f591313bdade_2_0`, 3rd `g3f643065e38_0_0`, 4th `h6417f591313bdade_2_16`, 6th `h6417f591313bdade_2_32`, 7th `h6417f591313bdade_2_48`.
If Mat deletes and recreates a block's slide, its ID changes. Fix in Settings → "Schedules and slides", or update `DEFAULTS.blocks` here. Get IDs from the Slides API or from the `#slide=id.…` part of the edit URL when that slide is selected.

## Look
- Welcome screen matches the Raven Band Hub: navy (#1f2a44) + gold (#c9a227), Oswald 600 for the wordmark (bundled in `assets/`, OFL license included), and the Hub's shield logo `assets/raven-logo.png`.
- The logo was extracted from the Hub (artificialfear/raven-hub-code, `src/RavenHubPage.html`) and is only 128×128, so it's capped at 220px tall to limit blur on big boards. A larger original would look sharper.
- Asset URLs carry `?v=<version>`; bump it when an asset changes so the board doesn't serve a cached copy.

## Warm-up timer (1.3.0, Mat 11/6)
- Mat gives 3–5 min to warm up/assemble; a student runs it. Gold ⏱ Timer pill bottom-left (always visible; the manual-override badge sits beside it). Panel: presets 3/4/5, +30s, Start/Pause/Resume, Reset, ⇄ corner, ⤢ full screen, ✕ hide (keeps counting). Opens bottom-left by default (Mat 11/6); running text "Assemble & warm up".
- Counts to a fixed end time (Date.now). Last 30 s gold; done = WebAudio chime ×3 (audio unlocked on the Start tap) + gold/navy flash; pops open if hidden; resets and closes 60 s after done.
- localStorage `agendaBoard.timer` {min, pos}. Test: 'warm-up timer' in tests/smoke.py.

## Pack-up alert (1.4.0, Mat 11/6)
- `packMinutes` (default 6, Settings, 0 = off) before each block's END by the bell schedule (not the lead-in, not what's on screen; overrides don't matter). Full-screen #packup: flashes 10 s, closes after 45 s or a tap; then #packPill "bell in m:ss" bottom-center until the bell. Fired once per block per day (localStorage `agendaBoard.packDone`, survives reloads).
- Sound: WebAudio chime. Browsers block sound until the page has been touched once since it loaded, so any tap on the board readies it (pointerdown → tUnlockAudio). After the board's browser restarts, someone must touch the page once or the first alert is silent (flash still shows).
- Tests: 3 pack-up cases in tests/smoke.py.

## Closing scores (1.5.0, Mat 11/7)
- Mat's choices: scores 1–3; anyone at the board can enter; cleared Mondays automatically; every score logged.
- Board: #btnScores "★ Closing" shown only when an agenda slide (not welcome, not Band Ninja) is on screen and Settings "Closing scores link" is filled. Panel = the slide's CLOSING table: other days read-only, today's column (header starting MON/TUE/WED/THU/FRI) gets 1/2/3/✕. Taps show at once, saves queued in order (one fetch each), failure → "Not saved · Try again". Slide iframe reloads when the panel closes after a save. Auto-closes after 2 min idle; closes at block change.
- Server: apps-script/ClosingScores.gs in the Daily Slides project, deployed as a Web app (Execute as Mat, Anyone). doGet ?k=<key>&a=get|set&block=&row=&day=&v= (key in Script Property closingKey, made by setupClosingScores). Finds the block slide by "<block> Block Agenda" text + table whose cell(0,0) starts "CLOSING"; rows/columns by label, so Mat can rename days (e.g. TUES next semester when IF moves to Thursday). Writes keep the cell's font/size/bold/color/alignment. Log: Daily Slides content sheet (1GeHtIMEPq2RIuceFiaXBoGpsz9tYpx442Q7AbzYp79E) tab "Closing Scores" (Date | Block | Day | Category | Score | Entered), one row per date+block+category, ✕ deletes it. clearClosingScores trigger Mondays 4 AM.
- Tests: 2 board cases in tests/smoke.py (fake web app), node tests/closing_gs_test.js (fake Slides/Sheets).

## End of class: pack-up → scoreboard (1.6.0, Mat 11/7)
- Mat scores in the last minutes after packing; students self-score from the board, so the scoreboard is full screen. School has no bells: say "class change", never "bell".
- packCheck: packMinutes (6) → #packup, stays up with "Closing scores in m:ss" when a scoreboard is planned (45 s auto-close only when not); scoreMinutes (2) → scoreChime + scoresOpen(true, block) (#scores.big) with #sChange "Class change in m:ss" until class change, then closes. Planned = scoreMinutes>0 + closingUrl + not Band Ninja + (table loaded ⇒ has today's column). Table prefetched when the end-of-class window starts. ✕ → pill "★ Closing scores · class change in…" (tap reopens). Fired once per block/day (packDone key + " score").
- Descriptions: settings.closingDesc lines "Category | 3 | 2 | 1" (Mat's wording shortened 11/7; Performance 1 and Attitude 2/1 written by Claude, Mat to confirm). Shown only on the big scoreboard; the current score's line turns gold.
- Test: 'end of class: pack-up -> scoreboard' in tests/smoke.py.

## Test mode (1.6.1)
- `?test=2026-11-09T08:29:45&speed=5` (speed 1–60): now() runs from that time at that speed. #testBar shows it + End test. In a test: a=set calls are faked (never sent; "Test only · not saved"), pack-up "done" marks aren't stored. Menu 🧪 Test end of class builds the URL: block on screen (else first block), today or next weekday, 15 s before pack-up, speed 5.

## Rhythm of the day, big (1.7.0, Mat 11/8)
- #btnRhythm (agenda slides only, body.can-rhythm) → #rhythm: a second iframe of the same block's slide sized so the rhythm card region (RHYTHM_EMU = rv*_rcard: x 411480, y 1271016, w 5074920, h 566928, +70000 pad; slide 9144000×5143500) is ~96% of the screen width (max 62% height), offset negative inside an overflow:hidden box. Google renders it at that size (sharp). Clicks go to the overlay (iframe pointer-events none). Copy dropped at block change. **If the rhythm card is moved/resized on the slides, update RHYTHM_EMU.** (Card moved 11/8 to y 1271016, h 566928 so OPENING doesn't touch it.)
- Bottom-left #leftBar flex row: Timer · Closing · Rhythm · override badge (moves to top-left while the timer is open).

## Timer size/placement (1.7.1, Mat 11/8)
- Mat: the timer must never cover the Work Session box (ends 64.4% down the slide); covering the Closing table (starts 65.8%) is fine. Compact timer = CSS in --u units (1% of the on-screen slide height, set by tFit() from the window, slide 16:9 centered). Bottom-left: left = slide left + 3% width, bottom = slide bottom + 1.5% height; ~25u tall, 84u wide (inside the Closing area at every size checked: 1280×1024 … 3840×2160). #leftBar moves just right of the open timer; ★ Closing hidden while it's open.
- 1.7.3 (Mat): label in .t-left centered over .t-time; .t-icons first in .t-right (top-right); running: .t-msg flex:1 centered between icons and .t-ctl; #tPlus2 (+30s, same handler) shown only while running; pills 10u wide, centered.
- 1.7.2 (Mat): #timer.running (any state but idle) hides .t-presets, shows .t-msg (now in .t-right) big in gold, shrinks Pause/Resume + Reset.

## No-flash reloads (1.7.4, Mat 11/9 after the first live day)
- Mat saw the board "flash/reload" in class = the refreshMinutes reload blanking the Google embed. loadSlide(url): new iframe.pending (opacity 0) appended behind; on load + SWAP_DELAY (2.5 s) it fades in and the old one is removed. The newest iframe always has id="frame" (tests read #frame src). clearSlides() on the welcome screen.
- Override badge = "Tap for auto" only, smaller.

## Scoring order (1.8.0, Mat 11/9)
- Mat scores Effort → Performance → Attitude. scoresPaint: active = first row with no value in today's column → cells get .up (gold label, gold outline/glow on .s-today); rows after it .later (opacity .38); all done → .s-done "✓ All three scores in". Pack-up list has step 4 "Have a seat and be ready for rehearsal scores" (Mat wrote "score"; plural used, told him).

## Buttons hide on the agenda (1.8.1, Mat 11/9, photo of the board)
- body.on-agenda (set in show()) + no body.ui-awake → #corner and #leftBar buttons opacity 0 / pointer-events none. Any pointerdown → wake() for WAKE_MS (5 s since 11/9, Mat; stays while a .sheet is open). Welcome screen unchanged (corner faint). "Tap for auto" badge always visible.
- #tapCatch (transparent, z 5) covers the slide iframes: taps wake the UI and never reach the Google viewer (its ◀ ▶ arrows were showing and could change slides).
- Tests: smoke.py sets window.__agendaKeepAwake in every context except the 'buttons hide until a tap' check.

## Timer end (1.8.2, Mat 11/9)
- T_FLASH_MS 8000 (class .flash on #timer.done), T_CLOSE_MS 12000 → reset + close.

## Method book (1.9.0, Mat 11/9)
- settings.bookUrl (Drive link, kept only in board Settings — the repo is public and the book is copyrighted, so the file ID is NOT in the code). #btnBook in #leftBar (body.has-book). #book overlay = iframe drive.google.com/file/d/<id>/preview (file must be "anyone with link"); ✕ Back to agenda; closes when shownKey changes (bookSync from show()). iframe src kept, so reopening stays on the page.
- Mat's file 11/9: "Traditions_-_clarinet.pdf" (clarinet edition; told him notes/fingerings are clarinet-specific).

## Settings from the sheet (1.9.1, Mat 11/9: the board can't sign in to Drive, so typing links there is painful)
- ClosingScores.gs v1.1: doGet a=config (key required, no block) → { config: {Setting: Value} } from Content Pool sheet tab "Board Settings" (A Setting | B Value | C Notes; made 11/9 via connector, sheetId 812345601). Mat must replace the file + Deploy → Manage deployments → New version (same URL).
- Board remoteConfig(): 1.5 s after load + every 10 min, if closingUrl is set; REMOTE_SETTINGS maps lower-case names to settings keys ("method book pdf link" → bookUrl); sheet value wins and is saved to localStorage. Errors ignored (older script returns "Unknown block").
- To add another remotely managed setting: add it to REMOTE_SETTINGS and a row in the tab.

## 2.0.0 (Mat 11/9): warnings, metronome, pass-off stats, pass-off line
- **Setup code:** built, then removed in 2.0.1 at Mat's choice (11/9): no copy of the closing link (even encrypted) goes on the public site. If the board's settings are wiped, the closing link is retyped in Settings; the warning says where.
- **Warnings** (#warns on the welcome screen, refreshWarns every 30 s): no closingUrl; ≥2 failed config fetches; school-hours "tap once" until the first pointerdown (redraw delayed 700 ms so it doesn't swallow the tap).
- **Metronome** (#metro inside #rhythm, clicks stopPropagation): WebAudio lookahead scheduler (25 ms tick, 120 ms ahead), square clicks 1760/1175 Hz, first bar = count-off shown as big numbers in #rTitle (fixed 13vh height), dots per beat. agendaBoard.metro {bpm, beats}. Stops on rhythmClose.
- **Stats** (#stats on the welcome screen): a=stats every 5 min while the welcome screen shows; per block {today, week (since Monday), quarter (Pass-Off Targets: Q start = previous Ends + 1; Q1 from "School year starts")} from Admin "Pass-Off Log" dated rows only. Leader by week outlined. settings.showStats === false hides it.
- **Line pill** (#linePill, top-right of the slide, Band Ninja slides only): a=line&block= every 30 s → waiting = today's "Pass-Off Line" rows (Progress Charts, newest 400) for "<block> Block" with blank Status; passedToday = today's Pass-Off Log rows for that block. Script caches stats 60 s, line 20 s.
- ClosingScores.gs v1.2 needs Mat to replace the file + Deploy → Manage deployments → New version. Tests: tests/board_counts_test.js, closing_gs_test.js (node), 5 new smoke cases.

## Rhythm counts (2.1.0, Mat 11/9; installed 11/9 ~11:40 PM: ClosingScores v1.4 deployed @5 by clasp, Mat granted full Drive; 779 pictures replaced + 1 same, old ones in Daily Rhythms/Old rhythm pictures 1--J8fXQQW6jS0-cqTeTz4VRN2wfN6Myr)
- "Show counts" (#mCounts in the metronome row, only with a closing link) toggles #rCounts under the zoomed rhythm; hidden again on every open (students try first). rhythmOpen → countsFetch: a=rhythm&block= (ClosingScores.gs v1.3: Script Property rhythm_<set> from Code.gs CONFIG.RHYTHM.BLOCKS → {name, meter, date, bytes = Drive file size, cached 10 min}) + ./rhythm-counts.json (fetched once). Counts shown only when lines[name].b === bytes, else "new rhythm pictures aren't in the folder yet".
- rhythm-counts.json: { v: 2, img: {w:1400,h:160}, lines: { name: { m: meter, b: bytes, c: [[x, label, kind]] } } }; x = fraction of image width (note head centre; held beats spread evenly between notes); kind n/r/h/hr. Board places x at RHYTHM_IMG_EMU (x 603940, w 4690000: Code.gs daily:rhythm image on every agenda slide) using rhythmLayout's px/EMU; font = min gap between labels (2.6–6vh).
- Generator: tools/rhythm (render.js, gen.js, counts.js; vexflow 4.2.5, jsdom 31.0.0, @resvg/resvg-js 2.6.2; `npm install && node gen.js out`). Seeded (20261104) so it is reproducible; v1 (11/4) was reproduced byte for byte before changing. v2: measure widths = VexFlow min width ×1.25 (≥ 6 units per sixteenth), leftover shared equally, justify 17 units short of the barline (v1 look); fitsLine rejects lines needing <1.12× min. **Images and rhythm-counts.json must always come from the same run** — copy out/rhythm-counts.json to the site root.
- Upload (ClosingScores.gs v1.4 doPost a=rhythmPut, key, ≤40 per call, rhythm names only): new PNG in the Daily Rhythms folder, a different old one moved to its subfolder "Old rhythm pictures" (never deleted; same size = skipped, so re-running is safe). The pictures are also published at rhythm-pictures/ on the site so a browser tab can send them.
- Daily Slides Apps Script project = "Class Agenda – Daily Slide Updater" 1tptuE3iTnOfA3KI-tAFGK6qCTdEKTFgWh6OiK6WpGoKXvKDLe9tdj_TG (files Code.js v2.4, ClosingScores.js, NinjaGoals.js — added + setupNinjaGoalsTrigger run 11/10 6:39 AM: daily ~5 AM trigger). Web app deployment AKfycbw9ThMFeLqxlurKz10_5gzwpOrfmoh2BhsYYksPOsESJ_htNiobf-u4xcMO1zuqbek-CA (always update this one: clasp deploy -i … -V n). Two other projects with the same name are older copies.
- Tests: tests/rhythm_counts_test.js (counting rules, the 780-entry file, a=rhythm, rhythmPut), 2 smoke cases (alignment screenshot with the real picture when tools/rhythm/out exists).

## World map (2.2.0, Mat 11/10; live 11/10 9:45 AM: board pushed, ClosingScores v1.5 deployed @6, checked on the real link reading the sheet)
- #btnMap → #mapView (z 34, like the book) with an iframe of map/ (loaded once, kept; mapSync closes it at class change; the map's ✕ posts {agendaMap:'close'}).
- map/index.html: d3 7.9.0 + topojson-client 3.1.0 + world-atlas 2.0.2 countries-110m.json, all vendored in map/ (npm pack; CDNs are blocked from the build box).
  Natural Earth projection, d3.zoom (1–14×); markers drawn in screen space. Continent colors from each country's centroid (BYNAME exceptions);
  badge spots for far-flung countries in CENTER. Modes: map (songs), instruments, timeline, mystery. window.__map = test hook.
- Content: map/data.json (built-in, from tools/map/make_data.py: songs = book titles + the book's own origin label only, never music/lyrics;
  facts checked 11/10). The Content Pool sheet (1GeHtIMEPq2RIuceFiaXBoGpsz9tYpx442Q7AbzYp79E) tabs **Map Songs** (Book # | Title | Book says | Country |
  Place | Lat | Lon | Composer | Fun fact | YouTube link | Show), **Map Composers** (Composer | Years | Born year | Era | Country | Born place/lat/lon |
  Worked place/lat/lon | Fun fact), **Map Countries** (Country | Flag | Continent | Hello | Known for | Fun fact | Music fact) win when they have rows
  (ClosingScores.gs v1.5 a=map, cached 60 s; songs replace the list, composers/countries merge by name; Show = No hides; country names like USA/England
  are mapped to the map's names). Needs the closing link in the board settings (localStorage, same origin) to read the sheet.
- Tests: 2 smoke cases (board button/close/class change, map content, mystery redaction; sheet override), tests/map_gs_test.js.

## Controls on the board (bottom-right, faded until touched)
- ⟳ refresh now · ⛶ full screen · ☰ menu
- Menu: force any block or the welcome screen (lasts until the next block change, shown by a gold badge bottom-left; tap badge to return to auto), IF Day and Band Ninja Day switches (today only, role=switch, menu stays open), Settings.
- Settings live in the board's localStorage only. Export/Import copies them between devices.

## Testing
`python3 tests/smoke.py [--shots DIR]` — serves locally, freezes the clock at 21 times (plus 7 Band Ninja Day checks) across regular/IF/weekend days, stubs Google requests, checks what's shown, and checks a manual override expires at the block change. Must be 28/28 before committing.

## Open items
- Semester 2 start date for the IF Tuesday→Thursday switch.
- Pass-Off Targets: Q2 changed to 10/30/50 on 11/6, so 8th Q3 (47) is now below Q2 and 7th Q2 = Q3 (30). Mat to review Q3/Q4.
- Confirm on the real board: full-screen button works in the ViewSonic browser, and the board's clock/time zone is correct.
- Possible later: small countdown or clock overlay on agenda slides; schedule exceptions (assemblies, early release) as dated entries.
