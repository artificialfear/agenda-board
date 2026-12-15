# Changelog

## 2.44.1 — 2026-12-15 (hidden failures)
- **Devices stay connected when the outside connection service drops.** A few seconds' hiccup used to kick off every student iPad
  in Rhythm Tap, the Playing Test phone remote and the concert display remote. Now connected devices carry on and only new ones wait.
- **Playing Test scores reach the sheet even if the board's browser can't save** (storage full or turned off).
- **Closing scores retry by themselves** after a failed save, and a save Google never answers is given up after 45 seconds instead
  of blocking every save behind it.
- A missed class job still caps Effort at 2 if the scores couldn't be read on the first try.
- Rhythm Tap asks for the name list again if it didn't load. Today's music on the map retries after a minute instead of ten.
- Closing the class jobs check shows its button at once.



## 2.44.0 — 2026-12-13 (one place for the IF switch)
- **Concert display remote needs its key.** The QR / remote panel now carries a secret key with the 4-letter code (shown as
  one "ABCD-K7Q2MX" pair, never in the bottom-bar chip). The code alone, or an old link, gets no program and can't change
  slides: the direct link says hello with the key first, and the web relay's ntfy.sh channel is named from code + key.
- **The IF day now comes from the Raven Band Hub.** ClosingScores v1.17 reads Hub Settings → IF Day, IF Day After Switch,
  IF Switch Date and hands them to the board (and the lesson plan generator) through a=config. Board Settings rows of the
  same names are only a backup now (used if the Hub can't be read or its row is blank).
- **Lunch & Learn "Auto".** Lunch & Learn days = "Auto" (also the built-in default) means every weekday except that day's IF
  day, so it moves from Tuesday-off to Thursday-off by itself at the switch (Mat: Tuesday is off because it's the IF day).
  A typed list ("Mon, Wed, Thu, Fri") still wins. The ☰ menu says "usual days: … (every day but the IF day)".
## 2.43.0 — 2026-12-13 (semester switch)
- **IF day comes from the sheet.** New Board Settings rows "IF day", "IF day after switch" and "IF switch date" (e.g.
  Tuesday · Thursday · 1/5/2027) win over the viewboard's own Settings, like the other rows. Before, the switch date was
  saved only on the viewboard and was blank, so the board would have kept using Tuesday's IF schedule in January.
  An unreadable value is ignored; a blank row keeps the board's own setting. The built-in switch date is now 2027-01-05.

## 2.42.1 — 2026-12-13 (privacy audit)
- **Closing scores link is hidden.** In ☰ → Settings it shows as dots, like a password; 👁 shows it while you paste or check
  it. The key in that link can read class lists and save playing-test scores, and Settings is open on the classroom viewboard.

## Concert display 1.2.2 — 2026-12-09 (Mat)
- **Now Playing stays put.** The song title card stays big in the middle for the whole piece; it no longer slides down and
  shrinks after 40 seconds.

## Concert display 1.2.1 — 2026-12-09 (Mat)
- **Bigger snowflake on the welcome title card** (about 15% larger). It now sits on its own at the right, and the title text
  fits the space beside it.

## 2.42.0 — 2026-12-09 (Mat)
- **Tidier buttons.** The bottom-left row is now just **⏱ Timer · ♪ Rhythm · More**. **More** opens a panel with everything
  else, grouped: Class (Closing, Jobs, Seats, Agenda/Concert), Music (Book, Articulation, Map), Club (the club links on the
  Club slide). Only the tools that apply right now show; picking one closes the panel (so does tapping elsewhere or 20 s).
- **Always tappable.** The row now sits on top of every pop-up (closing scores, pack-up, book, map, seats), so it never gets
  stuck underneath. A gold dot on More = today's songs are on the map. Closing and the other tools stay in More during warm-ups.

## Concert display 1.2.0 — 2026-12-09 (Mat)
- **Welcome button** (board bar and phone remote): holds the welcome title card on screen, no loop, until you pick
  something else. The countdown keeps running on it.
- **QR code for the program** on the welcome title card ("Scan for tonight's program"). It opens the Winter Concert
  Program slides, which must be shared "Anyone with the link: Viewer".

## Concert display 1.1.0 — 2026-12-09 (Mat)
- **Much bigger text.** Every screen now grows to fill most of the board (program cards, Up next, Now playing, reminders,
  Thank you). Up next lists the band's pieces one per line; Now playing shows the band name under the composer.
- **Phone remote works on cell data.** If the phone can't link straight to the board (phone on data, school firewall in the
  way), the remote now goes through a web relay instead and says "(web relay)". Nothing to set up; same 4-letter code.

## Concert display 1.0.1 — 2026-12-09 (Mat)
- **Fix: "WINTERLUDE" was cut off in full screen.** The title card is a bit smaller, and every card now shrinks itself to fit
  if it would run off the screen (any screen shape, any font quirk on the board).

## Concert display 1.0 — 2026-12-09 (Mat)
- **New page: stage.html** (artificialfear.github.io/agenda-board/stage.html) for the portable ViewBoard at concerts, in the
  Winterlude poster colors with the poster snowflake. Runs by itself: before 6:00 PM a pre-show loop (title card with a
  countdown, tonight's program band by band, phones/applause reminders, thanks to our guest); from 6:00 PM concert scenery
  (northern lights, growing snow crystals, the turning poster snowflake) with no titles. Once loaded it needs no internet.
- **Manual backup.** Next/Back step through Up next cards (band name + its pieces) and Now playing cards (title + composer;
  after 40 s it slides to the bottom of the screen). Works from a presenter clicker or keyboard (→/PageDown next, ←/PageUp back,
  B or . = scenery only, A = Auto, End = Thank you), from the bar that appears when the board is touched (Program list jumps
  to any piece), or from a phone: **stage-remote.html** with the 4-letter code shown in that bar.
- Edit the CONCERT block at the top of tools/stage/stage.src.html for the next concert, then run tools/stage/build_stage.py.

## 2.41.0 — 2026-12-09 (Mat)
- **Concert Day screen.** On a date in Board Settings "Concert dates", every band class sees a Concert Day screen instead of
  its agenda slide, all class long: tonight's arrive/perform times for every band (this class's band in gold with "YOU"),
  where, what to wear, what to bring, and the Concert Day Rule (no questions for Mr. G: ask yourself the five questions and
  ask three peers first). Timer, closing scores, pack-up, class jobs and 💺 Seats still work on top of it.
- **📋 Agenda** (bottom-left) flips that class back to its agenda slide; **🎺 Concert** brings the Concert Day screen back.
  The next class starts on the Concert Day screen again. Not shown on the welcome screen (it has its TODAY banner) or Club.
- New Board Settings rows: Concert times (Band | arrive | perform; …), Concert place, Concert attire, Concert bring,
  Concert screen (Off = no screen). Filled in for tonight's Winterlude concert.

## 2.40.0 — 2026-12-07 (Mat)
- **MAP testing schedule.** Mon 12/7 – Thu 12/10 the board follows the MAP bell times: 3rd 9:30–10:15, 4th 10:15–11:05,
  1st 12:05–12:40, 6th 1:15–1:55, 7th 1:55–2:30. Each slide still shows 3 minutes early, and pack-up comes 6 minutes before
  each class ends (10:09, 10:59, 12:34, 1:49, 2:24), then the closing scoreboard as usual. The welcome screen says "MAP Testing".
- MAP days replace the IF day (Tuesday 12/8): no Club slide and no automatic Band Ninja slides. ☰ → Band Ninja Day still works.
- **Settings → MAP testing schedule**: On/Off plus From/Through dates, so it can be reused for the next MAP window.

## 2.39.0 — 2026-12-04 (Mat)
- **Zoom on the seating chart.** Pinch, double-tap a spot (double-tap again = whole chart), the mouse wheel, or the new
  − Fit + buttons. Drag to move around while zoomed. The chart is redrawn sharp at each zoom level. Tapping outside the chart
  closes it only when not zoomed; ✕ Close always does. A "Pinch or double-tap to zoom" hint shows for 4 s.

## 2.38.0 — 2026-12-03 (Mat)
- **💺 Seats button.** During a class, 💺 Seats opens that class's concert seating chart full screen in audience view, so
  students can find their chairs. Tap anywhere to close; it also closes at class change. The button only shows when there is
  a chart for that grade: the newest PDF in the seating-chart Drive folder whose name has "flipped" and the grade ("7th grade
  (flipped).pdf"). Replace a PDF in the folder and the board picks it up within 10 minutes. Board Settings "Seating charts
  folder" = another folder (link or ID), or "off" to hide the button after the concert.
- The PDFs stay private: the Daily Slides script sends them through the board's keyed link, and the board keeps them in
  memory only. Drawn with pdf.js 2.16.105 (legacy build, in lib/pdfjs; the ViewBoard browser has no PDF viewer).

## 2.37.0 — 2026-12-03 (Mat)
- **Closing scores → Stage Managers, automatically.** Once everything on the end-of-class scoreboard is answered (all three
  scores and the Percussion Captains ✓/✗, in any order), the scoreboard closes by itself and the Stage Managers check comes
  right up. In 3rd Block (no percussion) it happens after the last score. It stays on screen through the bell until you tap
  Yes or No (then closes 2 seconds later), or until the next class starts. No second Stage Managers pop-up after the bell.
- Changing a score after everything's in doesn't close the scoreboard again.
- Band Ninja days work the same way: answering the Percussion Captains on the Class jobs check switches it to the Stage Managers.

## 2.36.0 — 2026-12-01 (Mat)
- **Faster pass-off line count:** the board checks every 3 seconds (was 6), and ClosingScores.gs v1.15 remembers its answer
  2 seconds (was 3). Part of making the whole line faster (the Dojo and Hub sped up the same day).
- **Fix: boards update themselves again.** Builds 2.33.0–2.35.0 went out with an empty version.json, so an open ViewBoard never
  reloaded itself onto them (Club slide, big pass-off card, faster line). Fixed, plus a test that catches it.

## 2.35.0 — 2026-12-01 (Mat)
- **Pass-off line keeps up.** The WAITING number now checks every 6 seconds (was 30). Students were often passed within a
  minute of joining, so the board was missing them. With ClosingScores.gs v1.14 pasted in, it's within about 10 seconds of
  the Hub; without it, within about 25 seconds.

## 2.34.0 — 2026-12-01 (Mat)
- **Big pass-off line on the Band Ninja slides.** The top of the right column is now a PASS-OFF LINE card with huge numbers:
  how many are **WAITING** in the Dojo line (gold) and how many **PASSED TODAY**. The numbers pop a little when they change and
  update about every 30 seconds. The small pill on the gold line is gone.
- The QR card is now a small white card at the bottom-right (QR + "Scan to view your Band Ninja progress"). The red Band Ninja
  picture and the ninja silhouettes over the QR are removed. Same on all three Ninja slides.

## 2.33.0 — 2026-12-01 (Mat)
- **Modern Band Club slide.** On every IF day (Tuesdays now, Thursdays after the semester switch) the board shows the new
  "Club Time: Modern Band" slide during club time, 9:09–9:49, whether or not clubs meet that day. It's the last slide in the
  Band_Ninja_Day deck, so you edit it in Google Slides like the Ninja slides (Today's Stations for Guitar, Bass Guitar, Drumset,
  Keyboard; Club Expectations; No Clubs Today?). It comes up 3 minutes early, like the 1st/3rd/6th Block slides.
- Same **PACK UP IN** countdown as the Band Ninja slides, red the last 2 minutes, then the pack-up screen at 9:43 ("be ready for
  class change"). No closing scores, class jobs, pass-off line, rhythm, map, articulation or book on the Club slide.
- **🎸 Club buttons:** Board Settings rows "Club link 1" and "Club link 2" (button name | Drive link) put buttons bottom-left on
  the Club slide that open the file full screen. The files must be shared "Anyone with the link can view".
- ☰ menu has a 🎸 Club button to force the Club slide. Settings has "Club time on IF days" (blank = off); the Board Settings
  row "Club time" wins over it. The welcome screen says "Next up: Modern Band Club at 9:09 AM".

## 2.32.0 — 2026-12-01 (Mat)
- **Pack-up countdown on Band Ninja slides.** "PACK UP IN 18:53" sits at the right end of the slide's header, counting down to
  pack-up time (the Pack-up alert setting, 6 minutes before class change). It turns red and pulses in the last 2 minutes, then
  goes away when the pack-up screen comes up. Only on Band Ninja slides (IF days, or when the menu turns Band Ninja Day on);
  never on regular agenda slides or the welcome screen. Pack-up alert = 0 turns it off too.
- The 🥋 Pass-off line pill moved down to sit on the gold line, under the countdown, and is a little smaller.

## 2.31.1 — 2026-11-20
- 🎵/🔊 Articulation / Dynamics of the day uses the board's **🔈 Speaker delay** (the same setting as Rhythm of the Day). The trainer's cursor and highlighted notes wait for the sound, so students playing along see the cursor where the music actually is.

## 2.31.0 — 2026-11-20
- New button on agenda slides next to 🌍 Map: **🎵 Articulation** or **🔊 Dynamics** of the day. It opens the Articulation & Dynamics Trainer full screen in Presentation mode, with Play, New, Show shapes, Articulation ⇄ Dynamics, tempo − / +, and Back to agenda.
- Articulation and Dynamics alternate by school day.
- Each class gets its level: 1st = 8th grade, 3rd/4th = 7th grade (shared example), 6th = 6th Intermediate, 7th = 6th Beginning.
- The example is the same all day for a class.
- Everyone reads the middle line and plays concert F, so every instrument reads it correctly.
- Hidden on the welcome screen and on Band Ninja days. Closes at class change, Back to agenda, or Esc.

## 2.30.0 — 2026-11-19 (Mat)
- **Season effects on the agenda slides, before class.** The welcome screen's seasonal effects (fall leaves, Halloween bats,
  holiday snow + twinkles, winter snow, concert-day sparkles) now also drift across the slide's header band (block name, date,
  concert countdown: everything above the gold line) while students come in. They fade out at the starting bell and stay off all
  class; nothing ever crosses the Opening / Work Session / Focus Wall / Closing cards. Works on Band Ninja slides too. Lead-in is
  3 minutes before 1st, 3rd and 6th; 4th and 7th only get the 1-minute passing time. Mar–Sep (no season): slides stay plain.
- **New Board Settings row "Slide animation"** (On · Off), separate from "Welcome animation". "Seasonal theme" Off turns both off.
  The slides in Google Slides are never changed; the board draws the effects on top.

## 2.29.0 — 2026-11-18 (Mat)
- **Drifting notes on the welcome screen.** A few faint music notes (♪ ♫) float slowly up behind the clock. CSS only, light enough
  for the ViewBoard; nothing moves on the slides or overlays.
- **Seasonal themes (welcome screen only).** Auto by the calendar: Fall (Oct–Nov, falling leaves, warm colors), Halloween (Oct 24–31,
  bats + leaves, purple/orange), Holidays (Dec, snow + red/green/gold twinkles), Winter (Jan–Feb, snow, icy blue). Mar–Sep: notes
  only. Concert days: gold sparkles + a "🎺 TODAY: Winter Concert 6:30 PM 🎺" banner (beats the season that day). Light theme has
  its own season colors. Slides, closing scores and every other screen keep the usual Raven Band colors.
- **Board Settings rows** (Content Pool): "Seasonal theme" (Auto · Off · Fall · Halloween · Winter · Holidays · Concert),
  "Concert dates" ("12/9 Winter Concert 6:30 PM; 3/12 Spring Concert", M/D or M/D/YYYY), "Welcome animation" (On · Off: colors
  stay, nothing moves). Blank or deleted row = Auto / none / On. A device set to reduce motion never animates.

## 2.28.0 + ClosingScores v1.13 — 2026-11-18 (Mat)
- **Playing test make-ups.** When today's slide names no test (e.g. only a "Playing Test Today" reminder), the playing test screen
  and the remote use that block's most recent test (last 30 days) and say "Make-up (test given Tue, 11/17)" with a gold outline,
  so the score is saved under the real test name. A test name on the slide (or typed in the ☰ menu) always wins. A make-up on file
  never turns the screen on by itself. The remote updates as soon as the board gets a new test name.

## AgendaFill v1.2 — 2026-11-17 (Mat) — Daily Slides script (deployment @15), no board change
- **Daily warm-up first in WORK SESSION.** Board Settings rows "Warm-up 1st" … "Warm-up 7th" (Foundations Book pg. 4, 10, 31 /
  Technique Builder #3 / #3 / #2 / Warm-Up Set #1). Added every morning at the top of the plan's items; not added twice if the plan
  already lists it; blank row = none. Band Ninja and Playing Test days too.
- **4 items fit at 16 pt.** WORK SESSION text boxes now fill their whole background card (108 pt tall, was 102), and on every
  block but 1st (QR code) they're wider (407 pt) so fewer items wrap. Items: 92% line spacing + 1 pt gap. The size estimate was
  wrong in v1.1 (no paragraph gaps counted), which is why 4 items still spilled; it now counts them and shrinks only when needed.
  Apps Script refuses setLineSpacing ("Invalid argument: spacing"), so 92% was set once through the Slides API and items inherit it.
- agendaFillTomorrow(): run from the editor to see tomorrow's slides the evening before.

## 2.27.1 — 2026-11-17 (Mat)
- World map passport: the NEW tag ("stamped in the last 7 days") now uses the local calendar. It used UTC, so after 7 pm
  a country lost its NEW tag a day early (only visible in the evening, never in class).
- The passport test failed from 11/17 on because its sample concert was dated 11/10 and the test used the real clock (NEW
  ran out). The test now pins the date, and a new check makes sure NEW really ends after 7 days.

## 2.27.0 — 2026-11-17 (Mat)
- **Hide the jobs card.** Tap the TODAY'S JOBS card on the slide (anywhere but a name) and it gets out of the way for the rest of
  that class, so DID YOU KNOW? shows again. A small gold "🥁 JOBS" tab stays in the corner; tap it to bring the card back.
  Next class (or tomorrow) the card is back on its own. Names still swap with two taps; the pack-up screen still shows the jobs.

## 2.26.0 — 2026-11-17 (Mat)
- **Playing tests on a 1–5 rubric.** The remote's score buttons are 5 Exceeds · 4 Strong · 3 Meets · 2 Approaching · 1 Beginning
  (was 4–1), so a strong-but-not-perfect playing test can still be an A (the Hub turns the score into a percent).
- Every score is saved with its scale: ClosingScores.gs v1.12 writes column H "Out Of" (5; an older board without sc= saves 4).
  Scores given before today keep their 1–4 meaning (Raven Band Hub v93 grades each score with its own table).

## 2.25.0 — 2026-11-17 (Mat)
- **Today's jobs on the agenda slide, all class.** The board draws a "TODAY'S JOBS" card on the slide: over the DID YOU KNOW?
  box on regular agenda slides, and in the empty strip under STAY ON TASK on Band Ninja slides. Drawn by the board (not
  written into the Google Slides), so swaps show at once and no student names go into the decks. Long names shrink to fit.
- **Absent students.** Tap a name on the slide card: it turns gold ("Absent? Tap to swap"); tap again within 4 s and the next
  one in line steps in. The absent student keeps the turn: they're on duty at that block's next class (before the rotation).
  The 🥁 Jobs screen / scoreboard name pills swap the same way (one tap there) and now show "↺ Undo swap (name)".

## 2.24.0 — 2026-11-17 (Mat)
- **AI voice for the jobs callout.** The names are now said by a natural AI voice (Piper "Amy", made offline here, nothing
  sent to any outside service) instead of the ViewBoard's built-in voice. One clip per student + phrase clips
  ("Percussion Captains", "Stage Managers", "and"), played back to back.
- The clips hold real student names, so they are NOT in this repo: they live in Mat's private Drive folder
  "Agenda Board Voices (private - student names)" and reach the board only through the keyed Daily Slides link
  (ClosingScores.gs v1.10, a=voices). The board fetches them at start-up and checks every 6 hours (re-downloads only when the file changes).
- If any name in today's callout has no clip (a new student) or a clip won't play, the whole callout falls back to the built-in voice.
- Board Settings "Say job names": Yes = AI voice, Built-in = always the built-in voice, No = chime + pulse only.
- tools/voice/make-voices.py makes the bundle (names + say-as fixes read from files kept outside the repo).

## 2.23.0 — 2026-11-17 (Mat)
- **Pack-up side by side** (screens wider than 3:2, like the ViewBoard): the 4 steps on the left (one line each, sized to the
  screen) and the class jobs card on the right, each job reading job / names (big) / what to do. 4:3 screens keep the
  stacked layout from 2.22.3.
- **Jobs callout**: 11 s after pack-up starts (once the screen stops flashing) the jobs card pulses, a bright three-note
  chime plays, and the board says the names out loud ("Percussion Captains: Jordan T. and Riley M. Stage Managers: …"),
  once per class. Board Settings row "Say job names" = No keeps the chime + pulse without the voice. The voice uses the
  ViewBoard's built-in speech; it needs the same one tap the chimes need.

## 2.22.3 — 2026-11-17 (Mat)
- Pack-up screen with class jobs: title, countdown and the 4 steps move up and tighten, the jobs card sits higher with bigger
  names, and "Tap anywhere to close" moves to the bottom-right corner (it was printed across the Stage Managers line).
  Checked at 1600×900, 1866×816, 1920×1080, 1366×768 and 1024×768.

## 2.22.2 — 2026-11-17 (Mat)
- Class job rows (Class jobs check + closing scoreboard) were unstyled on the ViewBoard: their CSS used `:is()`, which the
  board's older browser drops. Rewritten without it, and a new test (tests/old_browser_test.js) stops `:is()/:where()/:has()`,
  aspect-ratio and too-new emoji from coming back into index.html.
- New row layout: line 1 = job · name pills (same font) · ✓ Yes / ✗ No pinned to the right; line 2 (small) = the question ·
  🔥 streak. Nothing wraps into the buttons anymore. Footnotes say "A “No”" to match the buttons.

## 2.22.1 — 2026-11-17 (Mat)
- Stage Managers line reads "Stay after class to straighten every row of chairs + stands".
- The after-class check closes itself 2 s after it's answered (🥁 Jobs to change an answer).

## 2.22.0 — 2026-11-17 (Mat)
- **Stage Managers stay after the bell.** Their check moved off the closing scoreboard: right after class leaves, the board opens
  the Class jobs check with just the Stage Managers row ("1st Block · after class"). It closes by itself when the next block
  starts (at most 10 minutes). A ❌ lowers that block's Effort 3 → 2 on the slide for today (on Ninja days it carries, as in
  2.21.0). The pack-up line now says "Stay after the bell to straighten every row of chairs + stands".
- **🥁 Jobs** button (bottom-left, next to ★ Closing) brings the check back any time that day: all jobs for the block that just
  ended (or is packing up), with a chip per block that has jobs today.
- Stage Managers icon 🪑 → 🎬: the ViewBoard's emoji font is too old for 🪑 (it showed an empty box).
- Percussion Captains are unchanged (closing scoreboard / Ninja-day closing check).

## 2.21.0 — 2026-11-17 (Mat)
- **Class jobs on Band Ninja days.** No scoreboard on those days, so at closing-score time the board opens a **Class jobs check**
  screen instead: the day's Percussion Captains and Stage Managers with ✅ / ❌, swap-a-name, streaks (pack-up says "Class jobs
  check in …"). Close it with ✕; the 🥁 pill at the bottom brings it back until class change.
- A ❌ on a Ninja day **carries to that block's next regular rehearsal**: Effort can't be a 3 there (a 3 already given drops to
  2) and the scoreboard says why ("Class jobs weren't done on Tuesday (Band Ninja day) …"). Only that one rehearsal; ❌ then
  ✅ on the Ninja day cancels it. (agendaBoard.perc.carry[block] = { from, used }.)

## 2.20.0 — 2026-11-16 (Mat)
- **Stage Managers** (all five blocks): 2 a day straighten every row of chairs + stands, taking turns down the block's
  non-percussionists (Board Settings rows "Stage Managers 1st" … "7th", filled from the Band Ninja Tracker). Named on the pack-up
  screen under the Percussion Captains; the closing scoreboard has its own ✅ / ❌ row and its own 🔥 streak.
- A ❌ on either job = Effort can't be a 3 today (same as 2.19.0). Tap a name to swap in the next one (absent).
- The percussion code is now general "class jobs" (JOBS in index.html: a new job = one line + its Board Settings rows).
  2.19.0 percussion rotation, streaks and today's answers carry over unchanged. With two jobs showing, the full-screen
  scoreboard tightens a bit more so all three categories still fit (checked at 1920×1080, 1600×900, 1366×768, 1024×768).

## 2.19.0 — 2026-11-16 (Mat)
- **Percussion check** for the blocks with percussion (Board Settings rows "Percussion 1st/4th/6th/7th": "First L., …" in turn
  order; blank or missing = no check, e.g. 3rd Block). Two **Percussion Captains** a day per block, taking turns down the list
  (one if there's only one percussionist); the pack-up screen names them with "Sticks, mallets, timpani + mallet covers put away".
- Closing scoreboard (full-screen and ☰ Closing scores): "🥁 Percussion Captains … all put away? ✅ Yes / ❌ No", lit gold until
  answered. ❌ = Effort can't be a 3 today (like the pencil check): an Effort 3 already given drops to 2 (saved to the slide)
  and the 3 button is off. Tapping the same answer again clears it. Tap a captain's name to swap in the next percussionist
  (absent). 🔥 streak = days in a row ✅ for that block. The scoreboard tightens up so all three categories still fit.
- Kept on this board (agendaBoard.perc: rotation, today's captains + answer, last 120 answers per block); "Test end of class"
  never changes it.

## 2.18.0 — 2026-11-16 (Mat)
- **Big QR for Tap along**: tap the QR on the Tap along card (it has a 🔍 badge) and it fills the screen (~85% of the height),
  with the 4-letter code, the tap page address and a live "N students ready" count, so the back of the room can scan it.
  Tap anywhere (or Esc) to close; it also closes by itself on ▶ Count off, Turn off, or leaving the rhythm view.
  Closing it leaves the rhythm view open. Board only: no student reload needed.

## 2.17.1 — 2026-11-16 (Mat)
- **Fix: student screens zoomed in while tapping.** On iPads, two quick taps on the TAP pad counted as "double-tap to zoom"
  (Safari ignores `user-scalable=no`), so the page zoomed and the rhythm slid off the screen. New `nozoom.js` (tap.html +
  practice.html): every touch on the pad is only a tap (scoring unchanged, it still runs on pointerdown); quick double taps and
  pinches elsewhere don't zoom; a page that's already zoomed snaps back to 100% on the next touch. Buttons, the code box and the
  tempo slider work as before. Students must reload tap.html / practice.html to get this.

## 2.17.0 — 2026-11-14 (Mat)
- **Two-part rhythms**: 312 new pairs (24 for every level + time signature, rhythm-duos/ + rhythm-duos.json, made by
  tools/rhythm/gen-duo.js). Half the class plays Part 1, half Part 2, together. Each pair: both parts use the level's note values,
  they're spaced together so the same moment lines up in both pictures, the parts are never both resting, and at least 35% of
  the attacks belong to one part only (they interlock instead of doubling).
- Board: 👥 2-part next to 🎲 New rhythm. Both parts stack where the slide's rhythm was (each with its own counts), one moving
  line runs through both, Level / Time / 🎲 stay in two-part rhythms; 🔊 Hear it plays Both (Part 2 on a lower woodblock), Part 1
  or Part 2 (the other part dims). The slide is never changed.
- Tap along: students pick "I'm playing Part 1 / Part 2" on their screen (kept on the device) and are scored on that part;
  the problem-spot colors show under each part from the students who played it. The Tap along card stays above both parts.
- Rhythm Practice: 👥 2-part (or `?duo=1`): pick your part, 🔊 Hear it plays both, ▶ Tap it plays the other part on the
  woodblock while you tap yours. Best score kept per part.
- Fix (2.15.0): every tap on a student's screen redrew the rhythm picture.
- RhythmTime.mergeTimelines (one line position for both parts); tools/rhythm/gen.js now exports its tables (pool unchanged,
  checked byte for byte).

## 2.16.0 — 2026-11-14 (Mat)
- **Rhythm Practice** (`practice.html`): solo practice on a Chromebook / iPad / phone, meant to open from a Dojo button
  (`?lvl=6beg|6int|7th|8th`, optional `&m=4-4`, `&r=<picture>`). Level + Time pickers (6/8 only for 8th) and 🎲 New rhythm from
  the same 780 pictures + counts as the board; tempo −/+/slider (40–200); Show counts; 〰 Line on/off; 🔊 Hear it (woodblock on
  the notes over soft clicks); ▶ Tap it (this device's own metronome: one-bar count-off, then tap; space bar on Chromebooks),
  scored like Tap along (count-off tunes the device; same `rtap.cal`), then the counts turn green / yellow / red per note.
  Best score per rhythm kept on the device only (`practice.best`); nothing is sent anywhere.
- Dojo button: code + level mapping in `apps-script/DOJO_PRACTICE_BUTTON.md` (not deployed yet: needs Chrome).

## 2.15.0 — 2026-11-14 (Mat)
- Tap along: the students' screens show the same rhythm as the board, above the TAP pad (the picture from rhythm-pictures/,
  so today's rhythm, 🎲 New rhythm and the Level/Time pickers all show). During a round the gold line moves through it on the
  device's own clock (same timing as the scoring) and the count being played lights up. Counts show on devices only while
  "Show counts" is on at the board; the 〰 Moving line switch turns the devices' line off too.
  Board → devices: new `rhythm` message (pic, meter, counts, cnt, line), sent on join and whenever any of it changes.
  Students must reload tap.html to get this.

## 2.14.0 — 2026-11-14 (Mat)
- Lunch & Learn turns on by itself on **Mon, Wed, Thu, Fri** (8th 11:15–11:40 and 7th 12:15–12:35), no menu switch needed.
  Tuesday (fall IF day) stays off unless switched on. The ☰ switches still change TODAY only for one grade (off on a usual day,
  on on a Tuesday); tomorrow it's back to the usual days. Menu line shows "usual days: …" or "today only, usually on/off".
- New Board Settings row **"Lunch & Learn days"** changes the usual days (e.g. "Mon, Tue, Wed, Fri", "Mon-Fri", "M W Th F",
  "none"); unreadable text falls back to Mon, Wed, Thu, Fri.

## 2.13.0 — 2026-11-13 (Mat)
- Rhythm view: **Level** (6 Beg / 6 Int / 7th / 8th = the four rhythm sets) and **Time** (2/4, 3/4, 4/4; 6/8 only for 8th)
  chips next to 🎲 New rhythm. Picking one shows a random practice rhythm of that kind (switching to a level without 6/8 drops to
  4/4); New rhythm stays in the picked kind; the current kind is highlighted; ↩ Today's rhythm goes back.

## 2.12.2 — 2026-11-13 (Mat)
- Tap along ranking: percent, then Perfect count, then closest to the beat (devices now send `a` = average ms off; smaller wins,
  missing goes after). Exactly equal = shared place, next place skips (1, 1, 3). "±n ms" shows next to a percent someone else
  also has (card + big board). Older tap pages still score; they rank after equal students who sent accuracy.

## 2.12.1 — 2026-11-13 (Mat)
- Closing scores window: much bigger numbers (full-screen closing time: 11–12vh, was 5–8vh; opened by hand: 64–68px in a
  1500px card, was 30–32px in 980px), saved numbers white instead of grey.

## 2.12.0 — 2026-11-13 (Mat)
- Tap along: after each round the Top 5 + class average fill the middle of the screen for 5 s (#rtBig, z 36 over the rhythm
  view; tap to close sooner), then the corner card is back. Waits up to 3 s for the first score; late scores join; skipped while
  the next speed-ladder pass is playing (window.rhythmBusy), so a ladder shows it after the last pass.

## 2.11.0 — 2026-11-13 (Mat)
- **🔊 Hear it** (next to Count off): count-off, then the board plays the rhythm itself (woodblock "tock" on every note,
  hearTock) with softer clicks and the moving line; stops at the end. No tap-along round.
- **🪜 Speed ladder** (under the metronome): faster by +2/+4/+6/+8 up to a target (saved in agendaBoard.metro ladStep/ladTarget);
  each pass gets its own count-off, title shows "🪜 n BPM (pass of total)", tempo goes back at the end; any other stop ends it.
- **Class problem spots** after a tap-along round: devices send per-note hits (RTAP.score notes: 2/1/0); the board colors each
  note's count green ≥80% / yellow ≥50% / red (with the %), even with counts hidden; cleared by a new round, New rhythm, Turn off.

## 2.10.0 — 2026-11-13 (Mat)
- **🎲 New rhythm** in the Rhythm of the Day view: another picture from the same set and meter (rhythm-pictures/ on this site,
  with its counts) drawn over the slide's rhythm card (#rAlt, RHYTHM_IMG_EMU y/h added); counts, moving line, metronome
  stop and tap-along all use it. "↩ Today's rhythm" or reopening the view goes back. The slide in Drive is not changed.

## 2.9.2 — 2026-11-13 (Mat)
- "〰 Moving line: On/Off" under the metronome (saved with the metronome prefs, agendaBoard.metro.line).
- The metronome stops by itself after the rhythm's last beat (when the rhythm has counts; keeps going without counts and in
  the speaker-delay Tap test). A tap-along round that played to the end is not cancelled by that stop.
- Tap-along card: one line ("📱 n tapping · code") while the rhythm plays; otherwise scaled down when it would reach the rhythm
  (taller screens put the rhythm higher).

## 2.9.1 — 2026-11-13
- Tap along scoring fix (Mat: a perfect performance scored 47%). A steady lag (touchscreen, network clock, count-off not tapped
  or measured off) turned Perfects into Goods and sixteenths into Miss + extra. RTAP.scoreAligned tries every steady shift
  (5 ms steps) within ±min(200 ms, 0.3 beat) around the count-off measurement (else this device's last lag) and keeps the best;
  uneven playing still scores low, offbeat playing can't reach Perfect. Result shows "Device timing ±n ms" for checking.

## 2.9.0 — 2026-11-13
- **🔈 Speaker delay** (Mat: Bluetooth speaker plays late): under the metronome, "Speaker delay: n ms" opens − / + (10 ms), 0,
  and a **Tap test** (metronome plays; tap the gold button or space bar on each click you hear; 10 taps, first 2 skipped,
  median of tap − click-sent). The beat dots, count-off numbers and moving line all wait that long (metroDraw uses
  audio.currentTime − delay). Tap along uses it as the board's sound delay too. Saved in the board's settings (audioDelay).

## 2.8.0 — 2026-11-13
- **📱 Tap along** (Mat): students tap the Rhythm of the Day on school Chromebooks / iPads for a score.
  - Rhythm view → 📱 Tap along: card top-right with QR + 4-letter code (tap.html?c=CODE). Students pick their name from the
    class list (a=ptest roster, "First L."); a reload keeps the name; "Not you?" picks again; a class change asks again.
  - ▶ Count off starts a round on every device (rtap.js window.rtapStart from metroStart; Stop mid-way cancels it).
    Devices are silent; students tap with the count-off (median offset = that device's delay, kept in localStorage) then the
    rhythm. Space bar / any key works too. Clocks matched by pings (fastest round trip).
  - Scoring (RTAP.score, shared): Perfect ≤70 ms, Good ≤140 ms (both shrink for close notes), Miss, extra taps −25.
    Percent on the device with a tip; board card shows 🏆 Top 5 + class average. Just for fun: nothing saved (Mat 11/13).
  - Same PeerJS service as the Playing Test remote (peer "ravenband-rtap-v1-CODE"). Tests: tests/rtap_test.js, tests/rtap_smoke.py (18).

## 2.7.0 — 2026-11-13
- **Rhythm of the day: moving line** (Mat): after the metronome's count-off bar, a gold line moves through the rhythm once, in
  time with the clicks (starts on the downbeat, stops at the end), and the count it's on lights up when counts are shown.
  rhythmtime.js turns a line's counts (rhythm-counts.json) into a timeline in clicks (6/8 = eighths); the line goes straight
  between counts. Needs the counts (Daily Slides link set). The metronome's beats now follow the rhythm's meter when it loads.
  Also the timeline's note onsets, ready for student tap scoring. Tests: tests/rhythmtime_test.js (all 780 lines), smoke "rhythm moving line".
- tests/ptest_gs_test.js no longer depends on the day it runs.

## 2.6.0 — 2026-11-12
- **🥪 Lunch & Learn** (Mat; lunch.js): full-screen Raven Band page for Lunch & Learn in the band room.
  - ☰ → 🥪 Lunch & Learn · 8th grade / · 7th grade switches, today only (localStorage agendaBoard.lunchOn {date, 8th, 7th}).
  - Times: 8th 11:15–11:40, 7th 12:15–12:35; the Content Pool "Board Settings" rows "Lunch & Learn 8th/7th" win (start-end).
  - Start → big countdown "Pack up in" + the three rules. End − 5 min (PACK_MIN) → pack chime, 10 s flash, gold timer
    "Brain Break in" + the four pack-up steps (reopens even if hidden). End → score chime + "Time for Brain Break!" for 2 min.
  - Waits while a block is in session by its bell times (IF day: 4th ends 11:17). Never on weekends. ✕ Hide → 🥪 button on the left bar.
  - __board gained state() (schedule + inClass) and chime(kind). Tests: tests/lunch_smoke.py (27).

## 2.5.3 — 2026-11-12
- Wheel size set by the page itself (the ViewBoard's older browser ignores CSS aspect-ratio, so the wheel stayed small there).
- 2.5.2: the board updates itself: every 5 min it reads version.json (never cached) and reloads once with ?v=<build> when a newer
  build is out (not mid-spin; once per build per 10 min). **Bump BUILD in index.html and version.json together.**

## 2.5.1 — 2026-11-12
- Playing Test wheel much bigger (Mat): it fills the whole right side top to bottom; title, date and count moved into the left
  column; the buttons sit in the wheel's empty corners. The pointer is part of the wheel drawing with its tip just over the
  rim (names end a little short of it so the top name is never covered). After a spin the wheel holds still ~3 s with the
  winning slice outlined in white, then that name drops off.

## 2.5.0 — 2026-11-12
- **🎯 Playing Test day** (Mat): a full-screen Raven Band page for a class's playing test (ptest.js): what they're playing,
  Now playing + On deck, and a spinning name wheel ("First L.") that picks who goes next.
  - Turns on by itself when the block's slide has a line "Playing Test: …" (or "Playing Test" with the items under it);
    ☰ → 🎯 Playing Test switches it on/off for today, with a box for the test when the slide has none.
  - ✓ Done (played, off the wheel; On deck moves up) · ↺ Later (back on the wheel) · ⤺ Undo · 👥 Class list (absent) ·
    📋 Agenda (hide; 🎯 Playing Test on the left bar brings it back) · ☰ Menu. Progress kept per block per day.
- **📱 Remote** (remote.html, like Grudgeball's): QR / 4-letter code on the board, PIN from the Board Settings sheet
  ("Playing Test PIN"). Spin, pick by hand, mark absent, put back, undo, and **1–4 scores + notes** (4 Exceeds · 3 Meets ·
  2 Approaching · 1 Beginning). Scores only show on the remote; the board saves them (queued + retried) to the new
  "Playing Tests" tab: Date | Block | Student | Test | Score | Note | Saved.
- ClosingScores v1.8 (deployed @9): a=ptest (slide line + class list from the Band Ninja Tracker block tab as "First L." with
  short ids; full names never reach the board) and a=ptscore. Tests: tests/ptest_gs_test.js, tests/ptest_smoke.py.

## 2.4.2 — 2026-11-12
- **✕ Close always on screen** (Mat: "how do I close the map?"): on screens under ~1500 px wide the top bar pushed the Close
  button off the right edge. Now the title words hide below 1600 px (the 🌍 stays) and the tabs shrink below 1200 px, so
  Close fits at every width. Esc still closes the map too.

## 2.4.1 — 2026-11-11
- **U.S. state lines** on the map (Mat): thin lines between the states, from us-atlas states-10m (vendored as
  map/us-states-10m.json, loaded after the world map so the first draw isn't slower). They never catch taps (the U.S. is
  still one country to tap) and stay through redraws, mode changes and resizing.

## 2.4.0 — 2026-11-11
- **Tradition of Excellence Book 2** on the map: 72 pieces (rows 83–154 of Map Songs, new column N "Book" = 2) and 14 new composers.
  "♪ Book 2" switch next to Book 1 / Concert; Book 2 songs show "B2·72" and "Tradition of Excellence 2"; country cards list
  Book 1 and Book 2 separately; search says "Book 2 No. n"; ?song=2-72 opens Book 2 No. 72 (plain 72 = Book 1).
- ClosingScores v1.7 (deployed @8): a ToE line means the class's own book (1st Block = Book 2, others Book 1) unless the line
  says "Book 1" / "Book 2" / "ToE 2"; Book 2 songs are logged in Map Played as "2-n". Passport start songs stay Book 1 only.

## 2.3.0 — 2026-11-10 (night)
- **🌍 Today's music:** when a class's agenda is up, the board reads that slide's WORK SESSION box (ClosingScores v1.6 a=today):
  Tradition of Excellence Book 1 song numbers / titles on lines that say ToE, Tradition or Book 1 (3rd, 4th, 6th, 7th Block only),
  plus that band's concert pieces. The 🌍 button turns gold, "Today's music (n)", and opens the map on those songs.
- **🎺 Our concert music:** Map Songs rows with Book # "Concert" and an Ensemble (the Winter Concert pieces, researched;
  see the Check column). Green badges; a "All our music / ♪ Book 1 / 🎺 Concert" switch on the Songs map; 10 new composers.
- **🛂 Passport** mode: each class's countries light up from the new "Map Played" tab (filled from the slides every weekday
  ~3 PM and whenever the board asks; starting songs per class added once by setupMapPassport).
- **❓ Mystery Country team game:** 2–4 teams, 4/3/2/1 points by clues used, tap the team that got it; scores kept for the day.
- Small countries' ♪ badges are pushed apart (with a short line back to the country) and have a bigger tap area.
- Timeline: last names, more rows, and a scale that gives the many modern composers room.
- Links: map/?song=72, ?today=72|Abundant Joy&block=3rd, ?mode=passport&block=3rd.
- tests/smoke.py now counts its own checks (the total had fallen behind): 54.

## 2.2.2 — 2026-11-10
- World map: a song, composer or country whose name the map can't place is no longer a silent surprise. The Content Pool
  sheet's Country columns (Map Songs D, Map Composers E, Map Countries A) now get a red corner + note when a name won't be
  found (warning only, never blocks typing), checked against a hidden **Map Names** tab (224 names). Nothing shows on the map.
- The map understands everyday spellings and odd spacing: Dominican Republic, Ivory Coast, Türkiye, Burma, DRC, Eswatini,
  " japan " … (its own map names are things like "Dominican Rep." and "Côte d'Ivoire").
- Some small countries (Singapore, Malta, Barbados…) aren't on this map at all, so they get the red corner too.

## 2.2.1 — 2026-11-10
- Pack-up screen on Band Ninja days: step 4 says "Have a seat and be ready for class change" (no rehearsal scores those days). The scoreboard already stayed off on Band Ninja days.

## 2.2.0 — 2026-11-10
- 🌍 Map button (bottom-left, next to Book): full-screen "Music Around the World" (map/index.html, also works on its own at /map/).
  Songs: every Tradition of Excellence Book 1 piece with a named origin (71), ♪ count per country, tap a country for its card
  (flag, hello, known for, fun fact, music fact, its songs), tap a song for its pins (song place, composer born/worked, extra places)
  and the miles from Savannah. Search by title, book number, composer, country or instrument. Instruments: where 14 band
  instruments were invented. Timeline: composers by birth year across the eras. Mystery Country: up to 4 clues, Reveal.
  Listen: a YouTube link in the sheet plays inside the map; otherwise "Find on YouTube".
- Content lives in the Content Pool sheet tabs Map Songs / Map Composers / Map Countries (prefilled 11/10); the map falls back to
  map/data.json (tools/map/make_data.py). Needs ClosingScores.gs v1.5 (a=map).
- Closes by itself at class change, like the book.

## 2.1.0 — 2026-11-09
- ♪ Rhythm view: **Show counts** button (next to Count off). Counts start hidden every time the view opens, so students clap/count first, then tap to check. Style (Mat): 1 e + a; 6/8 = 1 2 3 4 5 6 (sixteenths between = +); rests in (parentheses); beats held through by a long note dimmed. Each count sits under its note.
- Daily Rhythms library remade (tools/rhythm, v2): measures sized by what they hold, so busy sixteenth measures never spill over a barline (some v1 7th/8th images did); lines too busy to print cleanly are skipped. Same 780 file names (60 per set + time signature), new rhythms. rhythm-counts.json (site root) has the counts + each image's size; the board shows counts only when the picture in Drive is the same size (so old pictures never get new counts).
- Needs ClosingScores.gs v1.3 (a=rhythm: which image Code.gs put on the block's slide + its size) and the new pictures in the Daily Rhythms folder.

## 2.0.1 — 2026-11-09
- Setup codes removed (Mat chose not to put even an encrypted copy of the closing link on the public site). The welcome-screen warning now says where to paste the link: ☰ → Settings → Closing scores link.

## 2.0.0 — 2026-11-09
- Setup code: ☰ → Settings → 🔑 Enter setup code (or the welcome-screen warning) restores the board's private links from an encrypted setup.json — nothing long to type on the board.
- Welcome-screen warnings: closing scores not connected (with Enter setup code), Daily Slides script unreachable, "tap the board once so the chimes can play" on school days until the first touch.
- Metronome in the ♪ Rhythm view: − / + tempo (4 BPM steps, 40–200), 2/3/4/6 beats, ▶ Count off = one bar of big count numbers with an accented click, then a steady click with beat dots; stops when the view closes. Tempo and beats are remembered.
- Welcome screen: pass-offs this week per class (this week's leader outlined in gold) with the quarter total under each.
- Band Ninja days: "🥋 Pass-off line: n waiting · ✓ n passed today" for the class on screen (from the Dojo's line), every 30 s.
- Needs ClosingScores.gs v1.2 (a=stats, a=line). Counts only, never student names.

## 1.9.1 — 2026-11-09
- The board reads settings from the "Board Settings" tab of the Daily Agenda Content Pool sheet (through the closing-scores script, ClosingScores.gs v1.1, a=config) at start and every 10 minutes, so links don't have to be typed on the board. First one: Method book PDF link.

## 1.9.0 — 2026-11-09
- 📖 Book button: opens the method book PDF (Google Drive link in Settings → "Method book PDF link") full screen in Google's viewer — scroll, zoom. "✕ Back to agenda" closes it; it also closes at class change and reopens on the same page later in the day.

## 1.8.2 — 2026-11-09
- Timer at 0:00: flashes for 8 s, shows a steady "Time's up" for 4 s, then closes and resets itself (was: flashing for a minute).

## 1.8.1 — 2026-11-09
- On agenda slides the buttons (Timer, Closing, Rhythm, ⟳ ⛶ ☰) are hidden; tap anywhere on the board to show them for 5 seconds (10 s in 1.8.1). "Tap for auto" stays visible.
- Taps on the slide no longer reach Google's viewer, so its ◀ ▶ arrows don't appear and students can't flip to another slide.

## 1.8.0 — 2026-11-09
- Pack-up screen step 4: "Have a seat and be ready for rehearsal scores".
- Closing scores go in order: the first category without a score today is highlighted gold (label + glowing outline round its buttons), the ones after it are dimmed; when all three are in it says "✓ All three scores in". Any row can still be corrected.

## 1.7.4 — 2026-11-09
- No more flashing: the 5-minute slide refresh (and block changes) load the fresh slide invisibly behind the one on screen and fade it in 2.5 s after it has loaded.
- Manual-mode badge is smaller and just says "Tap for auto".

## 1.7.3 — 2026-11-08
- Timer: "WARM-UP TIMER" centered over the countdown; ⇄ ⤢ ✕ top-right; while running, "Assemble & warm up" sits midway between the icons and three equal pills (Pause/Resume · Reset · +30s), centered under it.

## 1.7.2 — 2026-11-08
- Timer: once started, the 3/4/5 min and +30s buttons go away, "Assemble & warm up" shows large in their place, and Pause/Resume + Reset are small. Reset brings the presets back.

## 1.7.1 — 2026-11-08
- Warm-up timer is short and wide (time on the left, buttons on the right) and sized to the slide, so bottom-left it sits over the Closing table and never covers the Work Session box. The ♪ Rhythm button waits just to its right; ★ Closing hides while the timer is open.

## 1.7.0 — 2026-11-08
- ♪ Rhythm button (bottom-left, agenda slides): shows the rhythm of the day across the whole board width; tap anywhere (or Esc) to go back to the agenda. Closes itself when the block changes.
- Timer / Closing / Rhythm / manual badge now sit in one row bottom-left.

## 1.6.1 — 2026-11-07
- ☰ → 🧪 Test end of class: plays pack-up → scoreboard → class change for the block on screen (next school day if it's the weekend), 5× faster, with a pink TEST bar and End test. Scores tapped in a test are never sent. Any time can be tried with ?test=YYYY-MM-DDTHH:MM:SS&speed=n.

## 1.6.0 — 2026-11-07
- End of class is one sequence: 6:00 before class change "Pack up time!" (stays up as a countdown to scores), 2:00 before: rising chime + full-screen closing scoreboard (today's 1/2/3 buttons, earlier days, one-line meaning of each number, "Class change in m:ss") until class change. ✕ hides it; the gold pill brings it back. No scoreboard on Band Ninja days or when the slide has no column for today (then pack-up behaves as before).
- "Bell" is now "class change" everywhere (the school has no bells).
- Settings: Closing scoreboard minutes (2, 0 = off), Closing score descriptions (Category | 3 | 2 | 1 per line).

## 1.5.0 — 2026-11-07
- Closing scores: ★ Closing button (bottom-left, agenda slides only) opens a panel like the slide's CLOSING table. Tap 1 / 2 / 3 (or ✕) in today's column for Effort, Performance, Attitude. Saves through the Daily Slides web app (apps-script/ClosingScores.gs) into the slide table and a "Closing Scores" log tab; the slide reloads when the panel closes. Tables clear Mondays ~4 AM. Settings: "Closing scores link".

## 1.4.1 — 2026-11-07
- ☰ menu: IF Day and Band Ninja Day are on/off switches (today only); the menu stays open so you see the change.

## 1.4.0 — 2026-11-06
- Pack-up alert: 6 minutes before each block's bell (regular or IF schedule) the board chimes and flashes a full-screen "Pack up time!" with three steps (pack up your instrument, straighten your chair, push your music stand away from your feet). It flashes 10 s, stays up 45 s (tap to close), then a gold "🎒 Pack up · bell in m:ss" pill stays until the bell (tap it to see the steps again). Once per block per day. Settings: minutes before the bell, 0 = off.

## 1.3.1 — 2026-11-06
- Timer opens in the bottom-left corner of the agenda; running text says "Assemble & warm up".

## 1.3.0 — 2026-11-06
- Warm-up timer: gold ⏱ Timer button (bottom-left). 3/4/5 min, +30s, Start/Pause, Reset. Counts down in a corner over the slide (⇄ moves it, ⤢ full screen). Gold in the last 30 s; at 0 it chimes 3 times and flashes "Time's up · instruments up!", then tucks away after a minute. Keeps counting if hidden and pops back up when done. Remembers the last length and corner on the board.

## 1.2.1 — 2026-11-06
- Band Ninja Day slides restyled to the Raven look; quarter goal box filled each morning by apps-script/NinjaGoals.gs.

## 1.2.0 — 2026-11-06
- Band Ninja Day: on IF days each block shows its grade's Band Ninja Day slide (1st = 8th grade, 3rd/4th = 7th, 6th/7th = 6th) instead of the agenda.
- ☰ menu button turns Band Ninja Day on or off for today (any day). Settings: deck link and "Every IF day / Only when I turn it on".
- Welcome screen says "Band Ninja Day" on those days.

## 1.1.1 — 2026-11-06
- "Band" is gold to match the date and logo.
- Raven logo on both sides of the name, sized to the letter height.

## 1.1.0 — 2026-11-06
- Welcome screen now uses the Raven Band Hub look: gold shield logo, navy background, Oswald lettering, gold date.

## 1.0.0 — 2026-11-06
- First version. Shows the right block's agenda slide automatically on regular and IF days.
- Raven Band welcome screen with clock outside band blocks.
- Agenda appears 3 minutes early so students walking in see it.
- Manual override from the corner menu, ends at the next block change.
- Settings: deck link, IF day and semester switch date, lead-in minutes, refresh rate, theme, schedules.
