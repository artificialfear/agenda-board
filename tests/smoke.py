"""Smoke tests for agenda-board.

Serves the repo locally, freezes the browser clock at chosen times,
and checks which block (or the welcome screen) is on screen.
Google Slides requests are stubbed so tests run offline.

Run:  python3 tests/smoke.py            (checks only)
      python3 tests/smoke.py --shots DIR (also saves screenshots)
"""
import base64
import http.server
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
_RESULTS = [0]
import builtins as _bi
_print = _bi.print
def print(*a, **k):
    if a and isinstance(a[0], str) and a[0] in ("PASS", "FAIL"): _RESULTS[0] += 1
    _print(*a, **k)
PORT = 8765

# (label, ISO local time, expected shown)
# Nov 2026: Tue 10 = IF day, Wed 11 / Fri 6 = regular, Sat 7 = weekend
CASES = [
    ("regular before school",       "2026-11-06T07:30:00", "welcome"),
    ("regular 1st lead-in",         "2026-11-06T07:43:00", "1st"),
    ("regular 1st mid",             "2026-11-06T08:10:00", "1st"),
    ("regular 2nd planning",        "2026-11-06T09:00:00", "welcome"),
    ("regular 3rd",                 "2026-11-06T10:00:00", "3rd"),
    ("regular 3rd last minute",     "2026-11-06T10:19:30", "3rd"),
    ("regular 3rd->4th passing",    "2026-11-06T10:20:30", "4th"),
    ("regular 6th last minute",     "2026-11-06T13:44:30", "6th"),
    ("regular 6th->7th passing",    "2026-11-06T13:45:10", "7th"),
    ("IF 3rd->4th passing",         "2026-11-10T10:33:30", "4th"),
    ("regular 4th",                 "2026-11-06T11:00:00", "4th"),
    ("regular lunch",               "2026-11-06T12:00:00", "welcome"),
    ("regular 6th",                 "2026-11-06T13:30:00", "6th"),
    ("regular 7th",                 "2026-11-06T14:10:00", "7th"),
    ("regular after school",        "2026-11-06T14:45:00", "welcome"),
    ("IF 1st",                      "2026-11-10T08:20:00", "1st"),
    ("IF block (planning)",         "2026-11-10T08:45:00", "welcome"),
    ("IF club time",                "2026-11-10T09:30:00", "Club"),
    ("IF club lead-in",             "2026-11-10T09:07:00", "Club"),
    ("IF club->3rd passing",        "2026-11-10T09:49:30", "3rd"),
    ("regular at club time",        "2026-11-06T09:20:00", "welcome"),
    ("IF 3rd (regular would be 4th)", "2026-11-10T10:25:00", "3rd"),
    ("IF 7th",                      "2026-11-10T14:20:00", "7th"),
    ("weekend",                     "2026-11-07T10:00:00", "welcome"),
    # 2.40.0: MAP testing Mon 12/7 – Thu 12/10 2026 (default on): 3rd 9:30, 4th 10:15, 1st 12:05, 6th 1:15, 7th 1:55
    ("MAP 3rd lead-in",             "2026-12-07T09:28:00", "3rd"),
    ("MAP 3rd->4th passing",        "2026-12-07T10:15:30", "4th"),
    ("MAP 4th (regular: welcome)",  "2026-12-07T11:10:00", "welcome"),
    ("MAP 4th last minute",         "2026-12-07T11:04:30", "4th"),
    ("MAP 1st",                     "2026-12-07T12:20:00", "1st"),
    ("MAP after 1st (regular 6th)", "2026-12-07T13:00:00", "welcome"),
    ("MAP 6th",                     "2026-12-07T13:40:00", "6th"),
    ("MAP 6th->7th passing",        "2026-12-07T13:55:20", "7th"),
    ("MAP Tue: no club",            "2026-12-08T09:20:00", "welcome"),
    ("MAP Tue 3rd agenda, no ninja","2026-12-08T10:00:00", "3rd"),
    ("MAP Thu 1st",                 "2026-12-10T12:30:00", "1st"),
    ("after MAP: Fri regular 1st",  "2026-12-11T08:00:00", "1st"),
]

SHOTS = {"regular before school", "regular 3rd", "IF 3rd (regular would be 4th)"}

STUB_SLIDE = """<!doctype html><html><body style="margin:0;background:#fff;font:48px sans-serif;
display:flex;align-items:center;justify-content:center;height:100vh">STUB SLIDE: {sid}</body></html>"""



# 2.42.0: these buttons live in the More panel now. avail() = the tool is offered today (shown in the panel);
# more_click() opens More, then taps it, like Mat would.
def avail(pg, sel):
    return pg.evaluate("(s => { const e = document.querySelector(s); return !!e && getComputedStyle(e).display !== 'none'; })", sel)


def more_click(pg, sel):
    if not pg.evaluate("document.getElementById('moreSheet').classList.contains('open')"):
        pg.click("#btnMore")
    pg.click(sel)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(ROOT), **k)

    def log_message(self, *a):
        pass


def main():
    shots_dir = None
    if "--shots" in sys.argv:
        shots_dir = Path(sys.argv[sys.argv.index("--shots") + 1])
        shots_dir.mkdir(parents=True, exist_ok=True)

    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), Quiet)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    failures = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chromium")
        # The board hides its buttons until a tap; most checks click them directly, so keep them awake.
        _raw_new_context = browser.new_context
        def _awake_context(*a, **k):
            c = _raw_new_context(*a, **k); c.add_init_script("window.__agendaKeepAwake = true"); return c
        browser.new_context = _awake_context
        for label, iso, expected in CASES:
            ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")

            def stub(route):
                url = route.request.url
                sid = url.split("slide=id.")[1].split("&")[0] if "slide=id." in url else "none"
                route.fulfill(status=200, content_type="text/html", body=STUB_SLIDE.format(sid=sid))

            ctx.route("https://docs.google.com/**", stub)
            page = ctx.new_page()
            page.clock.set_fixed_time(iso)
            page.goto(f"http://127.0.0.1:{PORT}/index.html")
            page.wait_for_timeout(400)
            shown = page.evaluate("window.__agendaBoard.shown()")
            ok = shown == expected
            if expected != "welcome":
                src = page.get_attribute("#frame", "src") or ""
                key = "ninjaBlocks" if label.startswith("IF") else "blocks"
                sid = "club_mb" if expected == "Club" else page.evaluate(f"window.__agendaBoard.settings().{key}['{expected}']")
                ok = ok and f"slide=id.{sid}" in src and "/embed?" in src
            print(("PASS" if ok else "FAIL"), f"{label:34s} expected={expected:8s} got={shown}")
            failures += 0 if ok else 1
            if shots_dir and label in SHOTS:
                page.wait_for_timeout(300)
                page.screenshot(path=str(shots_dir / (label.replace(" ", "_").replace(">", "").replace("(", "").replace(")", "") + ".png")))
            ctx.close()

        # Band Ninja Day: IF days use the Band_Ninja_Day deck, one slide per grade
        NINJA = "1HLmyd7srbW3C_vkgyAofsAeZ3T4afLs5PmqXTEIKIYU"
        AGENDA = "1GVCu1ReJy-BPLXHb7omH8ijtz_c-XRWcftUtRguLMjY"
        ninja_cases = [
            ("ninja IF 1st -> 8th grade",  "2026-11-10T08:00:00", "1st", NINJA, "p3"),
            ("ninja IF 3rd -> 7th grade",  "2026-11-10T10:00:00", "3rd", NINJA, "p2"),
            ("ninja IF 4th -> 7th grade",  "2026-11-10T11:00:00", "4th", NINJA, "p2"),
            ("ninja IF 6th -> 6th grade",  "2026-11-10T13:00:00", "6th", NINJA, "p1"),
            ("ninja IF 7th -> 6th grade",  "2026-11-10T14:00:00", "7th", NINJA, "p1"),
            ("regular day keeps agenda",   "2026-11-11T10:00:00", "3rd", AGENDA, "g3f643065e38_0_0"),
        ]
        for label, iso, blk, deck, sid in ninja_cases:
            ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
            ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
            page = ctx.new_page()
            page.clock.set_fixed_time(iso)
            page.goto(f"http://127.0.0.1:{PORT}/index.html")
            page.wait_for_timeout(300)
            src = page.get_attribute("#frame", "src") or ""
            shown = page.evaluate("window.__agendaBoard.shown()")
            ok = shown == blk and f"/d/{deck}/embed?" in src and f"slide=id.{sid}" in src
            print(("PASS" if ok else "FAIL"), f"{label:34s} got={shown} src={src[40:110]}")
            failures += 0 if ok else 1
            if shots_dir and label.startswith("ninja IF 3rd"):
                page.screenshot(path=str(shots_dir / "ninja_if_3rd.png"))
            ctx.close()

        # Menu toggle: turn Band Ninja Day on for a regular day, then off again
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        page = ctx.new_page()
        page.clock.install(time="2026-11-11T10:00:00")
        page.goto(f"http://127.0.0.1:{PORT}/index.html")
        page.wait_for_timeout(300)
        page.click("#btnMenu"); page.click("#ninjaToggle"); page.wait_for_timeout(200)
        on = NINJA in (page.get_attribute("#frame", "src") or "") and page.get_attribute("#ninjaToggle", "aria-checked") == "true"
        page.click("#dayToggle"); page.wait_for_timeout(200)
        if_on = page.get_attribute("#dayToggle", "aria-checked") == "true" and page.evaluate("window.__agendaBoard.dayType(new Date())") == "if"
        if shots_dir:
            page.screenshot(path=str(shots_dir / "ninja_menu.png"))
        page.click("#dayToggle"); page.click("#ninjaToggle"); page.wait_for_timeout(200)
        off = AGENDA in (page.get_attribute("#frame", "src") or "") and page.get_attribute("#ninjaToggle", "aria-checked") == "false" \
            and page.get_attribute("#dayToggle", "aria-checked") == "false"
        page.click("#closeMenu")
        ok = on and off and if_on
        print(("PASS" if ok else "FAIL"), f"{'menu switches: ninja + IF day':34s} on={on} off={off}")
        failures += 0 if ok else 1
        ctx.close()

        # 2.40.0: MAP schedule — Settings toggle off, old saved schedules (no "map"), pack-up 6 min before the end, welcome label
        def mapctx(t, init=None):
            c = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
            c.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
            if init: c.add_init_script(init)
            pg = c.new_page(); pg.clock.install(time=t); pg.goto(f"http://127.0.0.1:{PORT}/index.html"); pg.wait_for_timeout(300)
            return c, pg
        ctx, page = mapctx("2026-12-07T12:20:00", "localStorage.setItem('agendaBoard.settings', JSON.stringify({mapOn: false}))")
        off_shown = page.evaluate("window.__agendaBoard.shown()"); off_type = page.evaluate("window.__agendaBoard.dayType(new Date())")
        ctx.close()
        old = ("localStorage.setItem('agendaBoard.settings', JSON.stringify({schedules: {regular: [['1st','07:45','08:36'],['3rd','09:29','10:20'],"
               "['4th','10:21','11:13'],['6th','12:54','13:45'],['7th','13:46','14:30']], 'if': [['1st','07:45','08:25'],['3rd','09:51','10:33'],"
               "['4th','10:35','11:17'],['6th','12:49','13:37'],['7th','13:39','14:27']]}}))")
        ctx, page = mapctx("2026-12-07T12:20:00", old); old_shown = page.evaluate("window.__agendaBoard.shown()"); ctx.close()
        ctx, page = mapctx("2026-12-07T10:08:50")                      # MAP 3rd ends 10:15 -> pack-up 10:09
        P = lambda: page.evaluate("window.__agendaBoard.pack()")
        pa = P(); page.clock.fast_forward("00:15"); pb = P()
        if shots_dir: page.screenshot(path=str(shots_dir / "map_packup.png"))
        ctx.close()
        ctx, page = mapctx("2026-12-07T11:50:00")   # after 8th Lunch & Learn (11:15–11:40)
        date_txt = page.inner_text("#date"); next_txt = page.inner_text("#next")
        if shots_dir: page.screenshot(path=str(shots_dir / "map_welcome.png"))
        page.click("#btnMenu"); day_sub = page.inner_text("#daySub"); page.click("#closeMenu")
        page.click("#btnMenu"); page.click("#openSettings"); page.wait_for_timeout(200)
        if shots_dir:
            page.locator("#sMapOn").scroll_into_view_if_needed(); page.screenshot(path=str(shots_dir / "map_settings.png"))
        form = page.evaluate("[sMapOn.value, sMapStart.value, sMapEnd.value]")
        page.select_option("#sMapOn", "0"); page.click("#saveSettings"); page.wait_for_timeout(200)
        saved_off = page.evaluate("JSON.parse(localStorage.getItem('agendaBoard.settings')).mapOn") is False and \
            page.evaluate("window.__agendaBoard.dayType(new Date())") == "regular"
        page.select_option("#sMapOn", "1"); page.click("#saveSettings"); page.wait_for_timeout(200)
        back_on = page.evaluate("window.__agendaBoard.dayType(new Date())") == "map" and \
            len(page.evaluate("window.__agendaBoard.settings().schedules.map")) == 5
        ctx.close()
        ok = (off_shown == "welcome" and off_type == "regular" and old_shown == "1st" and not pa["open"] and pb["open"]
              and "MAP Testing" in date_txt and "1st Block at 12:05" in next_txt and day_sub == "Off: MAP testing schedule"
              and form == ["1", "2026-12-07", "2026-12-10"] and saved_off and back_on)
        print(("PASS" if ok else "FAIL"), "MAP schedule: toggle, old settings, pack-up, labels" + ("" if ok else
              f" {[off_shown, off_type, old_shown, pa['open'], pb['open'], date_txt, next_txt, day_sub, form, saved_off, back_on]}"))
        failures += 0 if ok else 1
        # 2.42.1 (privacy audit 12/13/2026): the closing scores link (holds the ?k= key) is hidden in Settings.
        key_url = "https://script.google.com/macros/s/X/exec?k=secretkey123"
        ctx, page = mapctx("2026-12-07T11:50:00", "localStorage.setItem('agendaBoard.settings', JSON.stringify({closingUrl: '" + key_url + "'}))")
        page.click("#btnMenu"); page.click("#openSettings"); page.wait_for_timeout(200)
        k_type1 = page.evaluate("sClosing.type"); k_val = page.evaluate("sClosing.value")
        page.click("#sClosingShow"); k_type2 = page.evaluate("sClosing.type")
        page.click("#saveSettings"); page.wait_for_timeout(200)
        k_saved = page.evaluate("JSON.parse(localStorage.getItem('agendaBoard.settings')).closingUrl")
        page.click("#closeSettings"); page.wait_for_timeout(200)
        page.click("#btnMenu"); page.click("#openSettings"); page.wait_for_timeout(200)
        k_type3 = page.evaluate("sClosing.type")
        k_visible = "secretkey123" in page.inner_text("body")
        ctx.close()
        ok = (k_type1 == "password" and k_val == key_url and k_type2 == "text" and k_saved == key_url and k_type3 == "password"
              and not k_visible)
        print(("PASS" if ok else "FAIL"), "closing scores link hidden in Settings (2.42.1)" + ("" if ok else
              f" {[k_type1, k_val, k_type2, k_saved, k_type3, k_visible]}"))
        failures += 0 if ok else 1

        # Manual override: pick 6th during 3rd block, it should stick until 3rd ends, then go automatic
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        page = ctx.new_page()
        page.clock.install(time="2026-11-06T10:00:00")
        page.goto(f"http://127.0.0.1:{PORT}/index.html")
        page.wait_for_timeout(300)
        page.click("#btnMenu")
        page.click("text=6th Block")
        page.wait_for_timeout(200)
        s1 = page.evaluate("window.__agendaBoard.shown()")
        if shots_dir:
            page.click("#btnMenu")
            page.screenshot(path=str(shots_dir / "override_menu.png"))
            page.click("#closeMenu")
        page.clock.fast_forward("16:00")  # 10:16 still inside 3rd
        s2 = page.evaluate("window.__agendaBoard.shown()")
        page.clock.fast_forward("10:00")  # 10:26 -> 4th, override expired
        s3 = page.evaluate("window.__agendaBoard.shown()")
        ok = (s1, s2, s3) == ("6th", "6th", "4th")
        print(("PASS" if ok else "FAIL"), f"{'manual override expires':34s} got={(s1, s2, s3)}")
        failures += 0 if ok else 1
        ctx.close()

        # Warm-up timer: open, pick 3 min, start, pause/resume, hide, finishes -> pops back up, auto-tucks away
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        page = ctx.new_page()
        page.clock.install(time="2026-11-06T07:46:00")
        page.goto(f"http://127.0.0.1:{PORT}/index.html")
        page.wait_for_timeout(300)
        T = lambda: page.evaluate("window.__agendaBoard.timer()")
        page.click("#btnTimer"); page.click("#tPresets [data-min='3']")
        a = T()
        page.click("#tGo"); page.clock.fast_forward("01:00")
        b = T()
        page.click("#tGo"); page.clock.fast_forward("00:30"); c = T()      # paused: no change
        page.click("#tGo"); page.click("#tClose"); d = T()
        if shots_dir:
            page.click("#btnTimer"); page.clock.fast_forward("01:45"); page.wait_for_timeout(300)
            page.screenshot(path=str(shots_dir / "timer_low.png")); page.click("#tClose")
            page.clock.fast_forward("00:20")
        else:
            page.clock.fast_forward("02:05")
        e = T()
        if shots_dir:
            page.click("#tBig"); page.wait_for_timeout(200); page.screenshot(path=str(shots_dir / "timer_done_big.png")); page.click("#tBig")
        page.clock.fast_forward("00:13"); f = T()
        page.reload(); page.wait_for_timeout(300); page.click("#btnTimer"); g = T()   # remembers 3 min
        ok = (a["text"] == "3:00" and b["text"] == "2:00" and b["state"] == "run" and c["text"] == "2:00"
              and c["state"] == "pause" and not d["open"] and e["state"] == "done" and e["open"] and e["text"] == "0:00"
              and f["state"] == "idle" and not f["open"] and g["text"] == "3:00")
        print(("PASS" if ok else "FAIL"), f"{'warm-up timer':34s} {[x['state'] + ' ' + x['text'] for x in (a, b, c, d, e, f, g)]}")
        failures += 0 if ok else 1
        ctx.close()

        # Pack-up alert: 6 min before the bell, once per block, then a "bell in" pill until the bell
        def packctx(t, extra_init=None):
            c = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
            c.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
            if extra_init: c.add_init_script(extra_init)
            pg = c.new_page(); pg.clock.install(time=t); pg.goto(f"http://127.0.0.1:{PORT}/index.html"); pg.wait_for_timeout(300)
            return c, pg
        ctx, page = packctx("2026-11-06T08:29:50")            # regular 1st ends 8:36
        P = lambda: page.evaluate("window.__agendaBoard.pack()")
        a = P(); page.clock.fast_forward("00:15"); b = P()
        step4 = page.inner_text("#packStep4")
        if shots_dir: page.screenshot(path=str(shots_dir / "packup.png"))
        page.clock.fast_forward("00:12"); c = P()
        page.clock.fast_forward("00:40"); d = P()
        if shots_dir: page.screenshot(path=str(shots_dir / "packup_pill.png"))
        page.reload(); page.wait_for_timeout(300); e = P()    # no repeat after a reload
        page.clock.fast_forward("06:00"); f = P()              # past 8:36, bell rang
        ok = (not a["open"] and b["open"] and b["flash"] and c["open"] and not c["flash"] and not d["open"]
              and d["pill"].startswith("🎒 Pack up · class change in 5:") and not e["open"] and e["pill"] and not f["pill"] and not f["open"]
              and step4 == "Have a seat and be ready for rehearsal scores")
        print(("PASS" if ok else "FAIL"), f"{'pack-up alert (regular 1st)':34s} {[a, b, c, d, e, f]}" if not ok else "pack-up alert (regular 1st)")
        failures += 0 if ok else 1
        ctx.close()
        ctx, page = packctx("2026-11-10T08:19:30")            # IF 1st ends 8:25
        ok = page.evaluate("window.__agendaBoard.pack()")["open"] and page.inner_text("#packStep4") == "Have a seat and be ready for class change"
        if shots_dir: page.screenshot(path=str(shots_dir / "packup_ninja.png"))
        print(("PASS" if ok else "FAIL"), "pack-up alert (IF day schedule, Band Ninja: no scores)")
        failures += 0 if ok else 1
        ctx.close()
        # 2.32.0: Band Ninja slides count down to pack-up in the header (IF 1st 7:50–8:25, pack-up 8:19); red last 2 min
        ctx, page = packctx("2026-11-10T08:00:00")
        N = lambda: page.evaluate("window.__ninjaCd()")
        a = N(); vis_a = page.is_visible("#ninjaCd")
        if shots_dir: page.screenshot(path=str(shots_dir / "ninja_countdown.png"))
        page.clock.fast_forward("17:30"); b = N()                # 8:17:30 → 1:30 left, red
        if shots_dir: page.screenshot(path=str(shots_dir / "ninja_countdown_warn.png"))
        page.clock.fast_forward("01:40"); c = N()                # 8:19:10 → pack-up started, hidden
        ctx.close()
        ctx, page = packctx("2026-11-06T08:00:00"); d = N(); ctx.close()   # regular day agenda slide: never shown
        ctx, page = packctx("2026-11-10T08:00:00", "localStorage.setItem('agendaBoard.settings', JSON.stringify({packMinutes: 0}))"); e = N(); ctx.close()
        ok = (a["on"] and vis_a and a["text"] == "19:00" and not a["warn"] and b["on"] and b["warn"] and b["text"] == "1:30"
              and not c["on"] and not d["on"] and not e["on"])
        print(("PASS" if ok else "FAIL"), "Band Ninja pack-up countdown" + ("" if ok else f" {[a, b, c, d, e]}"))
        failures += 0 if ok else 1
        # 2.34.0: pass-off line = big numbers in the Ninja slide's PASS-OFF LINE card (not on the Club slide)
        def linectx(t):
            c = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
            c.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
            c.route("https://script.google.com/**", lambda r: r.fulfill(status=200, content_type="application/json",
                    body='{"ok":true,"block":"1st","waiting":3,"passedToday":12}' if "a=line" in r.request.url else '{"ok":true}'))
            c.add_init_script("localStorage.setItem('agendaBoard.settings', JSON.stringify({closingUrl: 'https://script.google.com/macros/s/x/exec'}))")
            pg = c.new_page(); pg.clock.install(time=t); pg.goto(f"http://127.0.0.1:{PORT}/index.html"); pg.wait_for_timeout(300)
            pg.clock.fast_forward("00:03"); pg.wait_for_timeout(300)
            return c, pg
        ctx, page = linectx("2026-11-10T08:00:00")
        ln = page.evaluate("window.__agendaBoard.stats().line"); box = page.locator("#linePill").bounding_box()
        if shots_dir: page.screenshot(path=str(shots_dir / "ninja_line.png"))
        ctx.close()
        ctx, page = linectx("2026-11-10T09:30:00"); lc = page.evaluate("window.__agendaBoard.stats().line"); ctx.close()
        ctx, page = linectx("2026-11-06T08:00:00"); lr = page.evaluate("window.__agendaBoard.stats().line"); ctx.close()
        ok = ln == "3 WAITING 12 PASSED TODAY" and box and box["x"] > 1600 * 0.66 and box["y"] > 900 * 0.27 and lc == "" and lr == ""
        print(("PASS" if ok else "FAIL"), "pass-off line card (Ninja only)" + ("" if ok else f" {[ln, box, lc, lr]}"))
        failures += 0 if ok else 1
        # 2.36.0: version.json must parse and name the same build as index.html (2.33.0–2.35.0 shipped it empty, so open
        # boards never reloaded themselves onto those builds)
        import json as _json, re as _re
        try:
            vj = _json.load(open(ROOT / "version.json")).get("build")
        except Exception as e:
            vj = "unreadable: %s" % e
        bm = _re.search(r'var BUILD = "([^"]+)"', open(ROOT / "index.html").read())
        ok = bool(bm) and vj == bm.group(1)
        print(("PASS" if ok else "FAIL"), "version.json matches BUILD" + ("" if ok else f" {vj!r} vs {bm and bm.group(1)!r}"))
        failures += 0 if ok else 1
        # 2.35.0/2.36.0: the line count follows a fast line (asks every 3 s)
        cnt = {"n": 0}
        def line_body(r):
            if "a=line" in r.request.url:
                cnt["n"] += 1
                w = 0 if cnt["n"] == 1 else 2
                r.fulfill(status=200, content_type="application/json", body='{"ok":true,"block":"1st","waiting":%d,"passedToday":4}' % w)
            else:
                r.fulfill(status=200, content_type="application/json", body='{"ok":true}')
        c = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        c.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        c.route("https://script.google.com/**", line_body)
        c.add_init_script("localStorage.setItem('agendaBoard.settings', JSON.stringify({closingUrl: 'https://script.google.com/macros/s/x/exec'}))")
        page = c.new_page(); page.clock.install(time="2026-11-10T08:00:00"); page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        page.clock.fast_forward("00:03"); page.wait_for_timeout(300); l1 = page.evaluate("window.__agendaBoard.stats().line")
        page.clock.fast_forward("00:04"); page.wait_for_timeout(300); l2 = page.evaluate("window.__agendaBoard.stats().line")
        c.close()
        ok = l1 == "0 WAITING 4 PASSED TODAY" and l2 == "2 WAITING 4 PASSED TODAY"
        print(("PASS" if ok else "FAIL"), "line count refreshes within 4 s" + ("" if ok else f" {[l1, l2]}"))
        failures += 0 if ok else 1
        # 2.33.0: Club slide (Modern Band) 9:09–9:49 on IF days: Band Ninja deck, countdown, pack-up at 9:43, no line/jobs/scores
        LINKS = "localStorage.setItem('agendaBoard.settings', JSON.stringify({clubLink1: 'Guitar Resources | https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWxYz12345/view?usp=sharing'}))"
        ctx, page = packctx("2026-11-10T09:30:00", LINKS)
        N = lambda: page.evaluate("window.__ninjaCd()")
        sh = page.evaluate("window.__board.shown()")
        a = N(); src = page.get_attribute("#frame", "src") or ""
        b1 = avail(page, "#btnClub1"); lab = page.inner_text("#btnClub1"); b2 = avail(page, "#btnClub2")
        book = avail(page, "#btnBook"); mp = avail(page, "#btnMap"); sj = page.evaluate("document.getElementById('slideJobs').classList.contains('on')")
        more_click(page, "#btnClub1"); page.wait_for_timeout(200)
        fsrc = page.get_attribute("#bookFrame", "src") or ""; opened = page.is_visible("#book")
        page.click("#bookClose")
        if shots_dir: page.screenshot(path=str(shots_dir / "club.png"))
        page.clock.fast_forward("13:20"); p1 = page.evaluate("window.__agendaBoard.pack()"); step4 = page.inner_text("#packStep4"); c = N()
        page.clock.fast_forward("06:40"); after = page.evaluate("window.__agendaBoard.shown()")
        ctx.close()
        ok = (sh["key"] is None and sh["club"] and NINJA in src and "slide=id.club_mb" in src and a["on"] and a["text"] == "13:00"
              and b1 and lab == "🎸 Guitar Resources" and not b2 and not book and not mp and not sj
              and opened and fsrc == "https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWxYz12345/preview"
              and p1["open"] and step4 == "Have a seat and be ready for class change" and not c["on"] and after == "3rd")
        print(("PASS" if ok else "FAIL"), "Club slide: deck, countdown, links, pack-up" + ("" if ok else f" {[sh, a, src[-60:], b1, lab, b2, book, mp, sj, opened, fsrc, p1, step4, c, after]}"))
        failures += 0 if ok else 1
        ctx, page = packctx("2026-11-10T09:30:00", "localStorage.setItem('agendaBoard.settings', JSON.stringify({club: ''}))")
        ok = page.evaluate("window.__agendaBoard.shown()") == "welcome"; ctx.close()
        print(("PASS" if ok else "FAIL"), "Club slide off (club time blank)")
        failures += 0 if ok else 1
        ctx, page = packctx("2026-11-06T08:31:00", "localStorage.setItem('agendaBoard.settings', JSON.stringify({packMinutes: 0}))")
        p0 = page.evaluate("window.__agendaBoard.pack()")
        ok = not p0["open"] and not p0["pill"]
        print(("PASS" if ok else "FAIL"), "pack-up alert off when set to 0")
        failures += 0 if ok else 1
        ctx.close()

        # Closing scores: panel shows today's column, taps save through the web app, slide reloads on close
        import json as _json
        from urllib.parse import urlparse, parse_qs
        state = {"days": ["MON", "WED", "THURS", "FRI"], "rows": ["Effort", "Performance", "Attitude"],
                 "values": [["", "", "", ""], ["2", "", "", ""], ["", "", "", ""]]}
        calls = []
        def fake_script(route):
            q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
            calls.append(q)
            if q.get("k") != "KEY":
                return route.fulfill(status=200, content_type="application/json", body=_json.dumps({"ok": False, "error": "Wrong key"}))
            if q.get("a") == "set":
                r = state["rows"].index(q["row"]); c = state["days"].index(q["day"]); state["values"][r][c] = q["v"]
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                          body=_json.dumps(dict(state, ok=True, block=q.get("block"))))
        init = "localStorage.setItem('agendaBoard.settings', JSON.stringify({closingUrl: 'https://script.google.com/macros/s/X/exec?k=KEY'}))"
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.add_init_script(init)
        loads = []
        def gstub(r):
            loads.append(r.request.url); r.fulfill(status=200, content_type="text/html", body="<p>stub</p>")
        ctx.route("https://docs.google.com/**", gstub)
        ctx.route("https://script.google.com/**", fake_script)
        page = ctx.new_page()
        page.clock.install(time="2026-11-06T10:10:00")            # Friday, 3rd Block
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        S = lambda: page.evaluate("window.__agendaBoard.scores()")
        can = S()["can"]
        more_click(page, "#btnScores"); page.wait_for_timeout(300)
        today = page.inner_text(".s-h.today")
        page.click("#sGrid button[data-r='0'][data-v='3']"); page.click("#sGrid button[data-r='2'][data-v='1']")
        page.wait_for_timeout(500)
        if shots_dir: page.screenshot(path=str(shots_dir / "closing_scores.png"))
        saved = state["values"][0][3] == "3" and state["values"][2][3] == "1" and S()["msg"].startswith("Saved")
        sets = [c for c in calls if c.get("a") == "set"]
        order_ok = [(c["row"], c["day"], c["v"], c["block"]) for c in sets] == [("Effort", "FRI", "3", "3rd"), ("Attitude", "FRI", "1", "3rd")]
        n_before = len(loads); page.click("#sClose"); page.wait_for_timeout(200)
        reloaded = len(loads) > n_before
        ok = can and today.startswith("FRI") and saved and order_ok and reloaded and not S()["open"]
        print(("PASS" if ok else "FAIL"), f"{'closing scores save + reload':34s}" + ("" if ok else f" {can} {today} {saved} {order_ok} {reloaded} {sets}"))
        failures += 0 if ok else 1
        # hidden on welcome screen and on Band Ninja days; Tuesday has no column
        page.clock.fast_forward("02:00:00"); page.wait_for_timeout(300)    # 12:10 lunch -> welcome
        hid = not S()["can"]
        ctx.close()
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.add_init_script(init)
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        ctx.route("https://script.google.com/**", fake_script)
        page = ctx.new_page(); page.clock.install(time="2026-11-10T10:00:00")   # IF Tuesday = Band Ninja slide
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        ninja_hidden = not S()["can"]
        page.click("#btnMenu"); page.click("#ninjaToggle"); page.click("#closeMenu"); page.wait_for_timeout(200)
        more_click(page, "#btnScores"); page.wait_for_timeout(300)
        no_col = "no column for today" in S()["msg"] and page.locator("#sGrid button[data-r]").count() == 0
        ok = hid and ninja_hidden and no_col
        print(("PASS" if ok else "FAIL"), f"{'closing scores hidden/no column':34s}" + ("" if ok else f" {hid} {ninja_hidden} {no_col} {S()['msg']}"))
        failures += 0 if ok else 1
        ctx.close()

        # End of class with closing scores: pack-up (6:00) counts down to the scoreboard (2:00), which runs until class change
        state["values"] = [["", "", "", ""], ["", "", "", ""], ["", "", "", ""]]
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.add_init_script(init)
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        ctx.route("https://script.google.com/**", fake_script)
        page = ctx.new_page(); page.clock.install(time="2026-11-06T08:30:05")   # Friday 1st, class change 8:36
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(600)
        P = lambda: page.evaluate("window.__agendaBoard.pack()")
        a1 = P(); line1 = page.inner_text("#packBell")
        page.clock.fast_forward("01:00"); a2 = P()                          # 8:31: still up (no 45 s close)
        page.clock.fast_forward("03:00"); page.wait_for_timeout(300)         # 8:34:05 -> scoreboard
        b = S(); pk = P()
        page.click("#sGrid button[data-r='1'][data-v='2']"); page.wait_for_timeout(400)
        if shots_dir: page.screenshot(path=str(shots_dir / "scoreboard.png"))
        desc_on = page.locator(".s-desc div.on").count() == 1
        up_name = page.inner_text("#sGrid .s-lab.up .s-name")                      # Performance scored first: Effort still up
        page.click("#sGrid button[data-r='0'][data-v='3']"); page.wait_for_timeout(300)
        up_next = page.inner_text("#sGrid .s-lab.up .s-name")                     # then Attitude (Performance done)
        desc_on = desc_on and up_name == "Effort" and up_next == "Attitude" and page.locator("#sGrid .s-today.later").count() == 0
        page.click("#sClose"); page.wait_for_timeout(200); pill = P()["pill"]
        page.click("#packPill"); page.wait_for_timeout(200); reopened = S()["big"]
        page.clock.fast_forward("02:00"); page.wait_for_timeout(300); c = S()   # 8:36:05 class change
        ok = (a1["open"] and line1.startswith("Closing scores in 3:5") and a2["open"] and b["open"] and b["big"]
              and b["change"].startswith("Class change in 1:5") and not pk["open"] and state["values"][1][3] == "2" and state["values"][0][3] == "3" and desc_on
              and pill.startswith("★ Closing scores · class change in") and reopened and not c["open"] and not c["big"])
        print(("PASS" if ok else "FAIL"), f"{'end of class: pack-up -> scoreboard':34s}" + ("" if ok else f" {a1} {line1} {a2} {b} {pk} {state['values']} {desc_on} {pill} {reopened} {c}"))
        failures += 0 if ok else 1
        ctx.close()

        # Test mode: menu button jumps to just before pack-up on the next school day; test runs never save scores
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.add_init_script(init)
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        ctx.route("https://script.google.com/**", fake_script)
        page = ctx.new_page(); page.clock.install(time="2026-11-07T10:15:00")      # Saturday
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        page.click("#btnMenu"); page.click("#testEnd"); page.wait_for_timeout(500)
        url_ok = "test=2026-11-09T08:29:45&speed=5" in page.url and page.is_visible("#testBar")
        ctx.close()
        calls.clear(); state["values"] = [["", "", "", ""], ["", "", "", ""], ["", "", "", ""]]
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.add_init_script(init)
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        ctx.route("https://script.google.com/**", fake_script)
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{PORT}/index.html?test=2026-11-09T08:29:50&speed=60")   # real clock, 60x
        page.wait_for_timeout(1500); p1 = page.evaluate("window.__agendaBoard.pack()")       # ~8:31: pack-up
        page.wait_for_timeout(3500); s1 = S()                                             # ~8:34:30: scoreboard (Monday column)
        today_ok = page.inner_text(".s-h.today").startswith("MON") if s1["open"] else False
        if s1["open"]: page.click("#sGrid button[data-r='0'][data-v='3']"); page.wait_for_timeout(400)
        if shots_dir: page.screenshot(path=str(shots_dir / "test_mode.png"))
        page.wait_for_timeout(2500); s2 = S()                                             # past 8:36
        no_save = not any(c.get("a") == "set" for c in calls) and state["values"][0][0] == ""
        ok = url_ok and p1["open"] and s1["big"] and today_ok and not s2["open"] and no_save
        print(("PASS" if ok else "FAIL"), f"{'test mode (menu + no saving)':34s}" + ("" if ok else f" {url_ok} {p1} {s1} {today_ok} {s2} {no_save} {calls}"))
        failures += 0 if ok else 1
        ctx.close()

        # Rhythm of the day: button on agenda slides only, opens a zoomed copy of the block's slide, tap to go back
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        page = ctx.new_page(); page.clock.install(time="2026-11-06T10:10:00")      # Friday 3rd Block
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        Rh = lambda: page.evaluate("window.__agendaBoard.rhythm()")
        r0 = Rh(); page.click("#btnRhythm"); page.wait_for_timeout(300); r1 = Rh()
        if shots_dir: page.screenshot(path=str(shots_dir / "rhythm_big.png"))
        page.mouse.click(960, 900); page.wait_for_timeout(200); r2 = Rh()
        # math: the card (with padding) fills ~96% of the width; frame is the whole slide, offset to the card
        w_ok = 1800 <= r1["view"][0] <= 1850 and abs(r1["frame"][0] / r1["frame"][1] - 9144000 / 5143500) < 0.01 and r1["frame"][2] < 0 and r1["frame"][3] < 0
        page.clock.fast_forward("01:00:00"); page.wait_for_timeout(300); r3 = Rh()   # 11:10 -> 4th block: copy dropped
        ok = (r0["can"] and not r0["open"] and r1["open"] and "slide=id.g3f643065e38_0_0" in r1["src"] and w_ok
              and not r2["open"] and r3["src"] == "")
        print(("PASS" if ok else "FAIL"), f"{'rhythm big view':34s}" + ("" if ok else f" {r0} {r1} {r2} {r3}"))
        failures += 0 if ok else 1
        ctx.close()

        # No-flash refresh: the 5-minute reload loads behind the slide on screen, then swaps; badge says only "Tap for auto"
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        page = ctx.new_page(); page.clock.install(time="2026-11-06T10:00:00")
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        F = lambda: page.evaluate("[...document.querySelectorAll('#agenda iframe')].map(f => [f.id, f.className])")
        f0 = F(); page.clock.fast_forward("05:01"); page.wait_for_timeout(200); f1 = F()
        page.clock.fast_forward("00:03"); page.wait_for_timeout(700); f2 = F()
        page.click("#btnMenu"); page.click("text=6th Block"); page.wait_for_timeout(200)
        btxt = page.inner_text("#overrideBadge")
        ok = (f0 == [["frame", ""]] and len(f1) == 2 and ["frame", "pending"] in f1 and f2 == [["frame", ""]] and btxt.strip() == "Tap for auto")
        print(("PASS" if ok else "FAIL"), f"{'no-flash refresh + short badge':34s}" + ("" if ok else f" {f0} {f1} {f2} {btxt!r}"))
        failures += 0 if ok else 1
        ctx.close()

        # Buttons hide on an agenda slide after 10 s; a tap on the slide shows them; taps never reach the slide
        ctx = _raw_new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        page = ctx.new_page(); page.clock.install(time="2026-11-06T10:00:00")
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        O = lambda: page.evaluate("[getComputedStyle(document.getElementById('corner')).opacity, getComputedStyle(document.getElementById('btnTimer')).opacity]")
        page.clock.fast_forward("00:06"); page.wait_for_timeout(400); hidden = O()
        top = page.evaluate("document.elementFromPoint(800, 450).id")
        page.mouse.click(800, 450); page.wait_for_timeout(400); shown = O()
        page.click("#btnTimer"); opened = page.is_visible("#timer")
        ok = hidden == ["0", "0"] and top == "tapCatch" and shown == ["1", "1"] and opened
        print(("PASS" if ok else "FAIL"), f"{'buttons hide until a tap':34s}" + ("" if ok else f" {hidden} {top} {shown} {opened}"))
        failures += 0 if ok else 1
        ctx.close()

        # Method book: button only when a Drive link is set; opens Drive's /preview; closes on ✕ and at class change
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.add_init_script("localStorage.setItem('agendaBoard.settings', JSON.stringify({bookUrl: 'https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWxYz012345/view?usp=sharing'}))")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        ctx.route("https://drive.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>book</p>"))
        page = ctx.new_page(); page.clock.install(time="2026-11-06T10:10:00")
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        B = lambda: page.evaluate("window.__agendaBoard.book()")
        b0 = B(); more_click(page, "#btnBook"); page.wait_for_timeout(200); b1 = B()
        page.click("#bookClose"); b2 = B()
        more_click(page, "#btnBook"); page.clock.fast_forward("00:15:00"); page.wait_for_timeout(300); b3 = B()   # 10:25 -> 4th block
        ok = (b0["has"] and not b0["open"] and b1["open"] and b1["src"] == "https://drive.google.com/file/d/1AbCdEfGhIjKlMnOpQrStUvWxYz012345/preview"
              and not b2["open"] and not b3["open"])
        print(("PASS" if ok else "FAIL"), f"{'method book viewer':34s}" + ("" if ok else f" {b0} {b1} {b2} {b3}"))
        failures += 0 if ok else 1
        ctx.close()

        # 2.38.0 💺 Seats: the class's flipped seating chart from the script (a=seats, base64 PDF, made-up names), drawn with pdf.js;
        # no chart → no button; same version (have=) → not sent again; closes at class change; never saved on the board
        def tiny_pdf(label):
            objs = ["<< /Type /Catalog /Pages 2 0 R >>", "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
                    "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 792 612] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
                    None, "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
            st = "BT /F1 40 Tf 100 300 Td (%s) Tj ET" % label
            objs[3] = "<< /Length %d >>\nstream\n%s\nendstream" % (len(st), st)
            out, offs = "%PDF-1.4\n", []
            for i, o in enumerate(objs):
                offs.append(len(out)); out += "%d 0 obj\n%s\nendobj\n" % (i + 1, o)
            x = len(out); out += "xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + "".join("%010d 00000 n \n" % o for o in offs)
            out += "trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x)
            return base64.b64encode(out.encode("latin-1")).decode()
        seat_calls = []
        def seats_script(route):
            q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
            if q.get("a") == "seats":
                seat_calls.append((q.get("block"), q.get("have", "")))
                if q.get("block") in ("3rd", "4th"):
                    body = {"ok": True, "same": True, "ver": "V7", "name": "7th grade (flipped)"} if q.get("have") == "V7" else \
                           {"ok": True, "ver": "V7", "name": "7th grade (flipped)", "pdf": tiny_pdf("Seat Test A. Sample")}
                else:
                    body = {"ok": True, "none": True}
            else:
                body = dict(state, ok=True)
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=_json.dumps(body))
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.add_init_script(init)
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        ctx.route("https://script.google.com/**", seats_script)
        page = ctx.new_page(); page.clock.install(time="2026-11-06T10:10:00")
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(500)
        S = lambda: page.evaluate("window.__agendaBoard.seats()")
        s0 = S(); vis0 = avail(page, "#btnSeats")
        more_click(page, "#btnSeats")
        for _ in range(40):
            page.wait_for_timeout(100)
            if S()["drawn"]: break
        s1 = S()
        ink = page.evaluate("""(function(){var c=document.getElementById('seatsCanvas'),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data,n=0;
          for(var i=0;i<d.length;i+=4) if(d[i]<100) n++; return n;})()""")
        if shots_dir: page.screenshot(path=str(shots_dir / "seats.png"))
        # 2.39.0 zoom: + zooms about the middle and redraws sharper; drag moves; tap outside does nothing while zoomed;
        # Fit goes back; double-tap zooms on that spot; wheel zooms; tap outside (not zoomed) closes
        page.click("#seatsIn"); page.click("#seatsIn"); page.wait_for_timeout(600); z1 = S()
        page.mouse.move(800, 400); page.mouse.down(); page.mouse.move(700, 350, steps=5); page.mouse.up(); page.wait_for_timeout(100); z2 = S()
        page.mouse.click(30, 30); page.wait_for_timeout(450); z3 = S()
        page.click("#seatsFit"); page.wait_for_timeout(100); z4 = S()
        page.mouse.dblclick(500, 300); page.wait_for_timeout(600); z5 = S()
        page.mouse.dblclick(800, 400); page.wait_for_timeout(100); z6 = S()
        page.mouse.move(800, 400); page.mouse.wheel(0, -300); page.wait_for_timeout(100); z7 = S()
        page.click("#seatsFit"); page.wait_for_timeout(100)
        z8 = page.evaluate("""(function(){var el=document.getElementById('seats');
          function f(t,id,x,y){el.dispatchEvent(new PointerEvent(t,{pointerId:id,pointerType:'touch',clientX:x,clientY:y,bubbles:true}));}
          f('pointerdown',1,700,400); f('pointerdown',2,900,400); f('pointermove',2,1000,400); f('pointermove',2,1100,400);
          f('pointerup',2,1100,400); f('pointerup',1,700,400); return window.__agendaBoard.seats();})()""")
        page.click("#seatsFit"); page.wait_for_timeout(450)
        zok = (abs(z8["z"] - 2) < 0.01 and abs(z1["z"] - 2.25) < 0.01 and z1["css"][0] > s1["css"][0] * 2.2 and z1["cv"][0] > s1["cv"][0] * 2
               and z2["tx"] < -50 and z2["ty"] < -20 and z3["open"] and z4["z"] == 1 and z4["tx"] == 0
               and abs(z5["z"] - 2.5) < 0.01 and z5["tx"] > 100 and z6["z"] == 1 and z7["z"] > 1.1)
        print(("PASS" if zok else "FAIL"), f"{'seats: zoom, pan, fit':34s}" + ("" if zok else f" {s1} {z1} {z2} {z3} {z4} {z5} {z6} {z7} {z8}"))
        failures += 0 if zok else 1
        page.mouse.click(30, 30); page.wait_for_timeout(100); s2 = S()
        stored = page.evaluate("JSON.stringify(localStorage).indexOf('Seat Test') >= 0 || JSON.stringify(localStorage).indexOf('JVBER') >= 0")
        more_click(page, "#btnSeats"); page.wait_for_timeout(200)
        page.clock.fast_forward("00:15:00"); page.wait_for_timeout(500); s3 = S()                     # 10:25 -> 4th block (same grade)
        page.clock.fast_forward("01:30:00"); page.wait_for_timeout(500); s4 = S(); vis4 = avail(page, "#btnSeats")
        haves = [h for b, h in seat_calls if b == "4th"]
        ok = (s0["has"] and vis0 and s1["open"] and s1["drawn"].startswith("V7|") and s1["cv"][0] > 1000 and ink > 50
              and not s2["open"] and not stored and not s3["open"] and haves[:1] == [""] and not s4["has"] and not vis4
              and ("3rd", "") in seat_calls)
        print(("PASS" if ok else "FAIL"), f"{'seats: flipped chart per class':34s}" + ("" if ok else f" {s0} {vis0} {s1} {ink} {s2} {stored} {s3} {s4} {vis4} {seat_calls}"))
        failures += 0 if ok else 1
        ctx.close()

        # Settings from the sheet: the script's a=config supplies the method book link; the board saves it
        def cfg_script(route):
            q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
            body = {"ok": True, "config": {"Method book PDF link": "https://drive.google.com/file/d/1ZyXwVuTsRqPoNmLkJiHgFeDcBa98765/view"}} \
                if q.get("a") == "config" else dict(state, ok=True)
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=_json.dumps(body))
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.add_init_script(init)
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        ctx.route("https://script.google.com/**", cfg_script)
        page = ctx.new_page(); page.clock.install(time="2026-11-06T10:10:00")
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        before = page.evaluate("window.__agendaBoard.book().has")
        page.clock.fast_forward("00:03"); page.wait_for_timeout(400)
        after = page.evaluate("window.__agendaBoard.book().has")
        stored = page.evaluate("JSON.parse(localStorage.getItem('agendaBoard.settings')).bookUrl")
        ok = (not before) and after and stored.endswith("1ZyXwVuTsRqPoNmLkJiHgFeDcBa98765/view")
        print(("PASS" if ok else "FAIL"), f"{'settings from the sheet':34s}" + ("" if ok else f" {before} {after} {stored}"))
        failures += 0 if ok else 1
        ctx.close()

        # 2.43.0 (Mat 12/13): IF day + switch date come from Board Settings; a viewboard saved with no switch date follows the sheet
        def if_ctx(t, cfg):
            def h(route):
                q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
                body = {"ok": True, "config": cfg} if q.get("a") == "config" else dict(state, ok=True)
                route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=_json.dumps(body))
            c = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
            c.add_init_script(init)
            c.add_init_script("(function(){var s=JSON.parse(localStorage.getItem('agendaBoard.settings')||'{}');"
                              "s.switchDate='';s.ifDay=2;s.ifDayLater=2;localStorage.setItem('agendaBoard.settings',JSON.stringify(s));})()")
            c.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
            c.route("https://script.google.com/**", h)
            pg = c.new_page(); pg.clock.install(time=t); pg.goto(f"http://127.0.0.1:{PORT}/index.html"); pg.wait_for_timeout(300)
            pg.clock.fast_forward("00:03"); pg.wait_for_timeout(400)
            return c, pg
        good = {"IF day": "Tuesday", "IF day after switch": "Thu", "IF switch date": "1/5/2027"}
        ctx, page = if_ctx("2027-01-07T10:00:00", good)
        thu = page.evaluate("window.__agendaBoard.dayType(new Date())")
        st = page.evaluate("(function(s){return [s.ifDay, s.ifDayLater, s.switchDate]})(window.__agendaBoard.settings())")
        ctx.close()
        ctx, page = if_ctx("2027-01-05T10:00:00", good); tue = page.evaluate("window.__agendaBoard.dayType(new Date())"); ctx.close()
        ctx, page = if_ctx("2026-12-15T10:00:00", good); fall = page.evaluate("window.__agendaBoard.dayType(new Date())"); ctx.close()
        ctx, page = if_ctx("2027-01-07T10:00:00", {"IF day": "banana", "IF day after switch": "someday", "IF switch date": "soon"})
        bad = page.evaluate("(function(s){return [s.ifDay, s.ifDayLater, s.switchDate]})(window.__agendaBoard.settings())"); ctx.close()
        ok = thu == "if" and tue == "regular" and fall == "if" and st == [2, 4, "2027-01-05"] and bad == [2, 2, ""]
        print(("PASS" if ok else "FAIL"), f"{'IF day + switch from the sheet':34s}" + ("" if ok else f" {thu} {tue} {fall} {st} {bad}"))
        failures += 0 if ok else 1

        # Warnings on the welcome screen: closing link missing; "tap once" for sound until the first touch
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        page = ctx.new_page(); page.clock.install(time="2026-11-06T12:00:00")     # lunch: welcome screen
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(400)
        w1 = page.inner_text("#warns")
        if shots_dir: page.screenshot(path=str(shots_dir / "warns.png"))
        page.mouse.click(800, 450); page.wait_for_timeout(900); w2 = page.inner_text("#warns")
        ok = "aren't connected" in w1 and "Tap the board once" in w1 and "Tap the board once" not in w2 and "aren't connected" in w2
        print(("PASS" if ok else "FAIL"), f"{'welcome warnings':34s}" + ("" if ok else f" {w1!r} {w2!r}"))
        failures += 0 if ok else 1
        ctx.close()

        # Metronome in the rhythm view: count-off numbers in the title, then dots keep time; tapping it never closes the view
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{PORT}/index.html?test=2026-11-06T10:05:00&speed=1"); page.wait_for_timeout(400)
        M = lambda: page.evaluate("window.__agendaBoard.metro()")
        page.click("#btnRhythm"); page.wait_for_timeout(300)
        page.click("#mFaster"); page.click("#mFaster"); page.click("#mBeats button[data-b='3']")
        m0 = M()
        page.click("#mGo"); page.wait_for_timeout(450); m1 = M()                     # 88 bpm, 3 beats: inside the count-off
        if shots_dir: page.screenshot(path=str(shots_dir / "metronome_countoff.png"))
        page.wait_for_timeout(2600); m2 = M()                                         # past the count-off bar (~2 s)
        if shots_dir: page.screenshot(path=str(shots_dir / "metronome.png"))
        still_open = page.evaluate("window.__agendaBoard.rhythm().open")
        page.mouse.click(960, 1040); page.wait_for_timeout(200); m3 = M()             # tap outside: closes view + stops
        ok = (m0["bpm"] == 88 and m0["beats"] == 3 and m1["on"] and m1["title"] in ("1", "2", "3") and m2["on"]
              and m2["title"].startswith("RHYTHM OF THE DAY") and "1" in m2["dot"] and still_open and not m3["on"]
              and not page.evaluate("window.__agendaBoard.rhythm().open"))
        print(("PASS" if ok else "FAIL"), f"{'metronome count-off':34s}" + ("" if ok else f" {m0} {m1} {m2} {still_open} {m3}"))
        failures += 0 if ok else 1
        ctx.close()

        # Show counts in the rhythm view: hidden at first, then lined up under the real image (a=rhythm)
        import base64 as _b64, os as _os
        rpng = _os.path.join(_os.path.dirname(__file__), "..", "tools", "rhythm", "out", "8th_4-4_004.png")
        # the board's own counts file (site root); the real picture too when tools/rhythm/out is here
        rbytes = _json.load(open(_os.path.join(_os.path.dirname(__file__), "..", "rhythm-counts.json")))["lines"]["8th_4-4_004.png"]["b"]
        rstate = {"bytes": rbytes}
        if not _os.path.exists(rpng): rpng = _os.path.join(_os.path.dirname(__file__), "..", "rhythm-pictures", "8th_4-4_004.png")
        img = ("data:image/png;base64," + _b64.b64encode(open(rpng, "rb").read()).decode()) if _os.path.exists(rpng) else ""
        slide_html = ('<body style="margin:0;background:#1f2a44"><div style="position:absolute;left:4.494%;top:24.711%;width:55.501%;'
                      'height:11.022%;background:#fff;border-radius:6px"></div>'
                      + (f'<img src="{img}" style="position:absolute;left:6.6048%;top:25.0117%;width:51.2905%;height:10.4209%">' if img else "")
                      + '</body>')
        rcalls = []
        def rhythm_script(route):
            q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
            rcalls.append(q.get("a"))
            body = ({"ok": True, "block": q.get("block"), "set": "8th", "name": "8th_4-4_004.png", "meter": "4/4", "bytes": rstate["bytes"]}
                    if q.get("a") == "rhythm" else {"ok": True, "config": {}})
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=_json.dumps(body))
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
        ctx.add_init_script(init)
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body=slide_html))
        ctx.route("https://script.google.com/**", rhythm_script)
        page = ctx.new_page(); page.clock.install(time="2026-11-06T08:10:00")      # Friday 1st Block
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        page.click("#btnRhythm"); page.wait_for_timeout(600)
        c0 = page.evaluate("window.__agendaBoard.rhythm().counts")
        vis0 = page.evaluate("getComputedStyle(document.querySelector('#rCounts span')).visibility")
        if shots_dir: page.screenshot(path=str(shots_dir / "rhythm_counts_hidden.png"))
        page.click("#mCounts"); page.wait_for_timeout(200)
        c1 = page.evaluate("window.__agendaBoard.rhythm()")
        vis1 = page.evaluate("getComputedStyle(document.querySelector('#rCounts span')).visibility")
        if shots_dir: page.screenshot(path=str(shots_dir / "rhythm_counts.png"))
        page.mouse.click(960, 1060); page.wait_for_timeout(200)                     # tap outside closes; reopening hides the counts again
        page.click("#btnRhythm"); page.wait_for_timeout(400)
        c2 = page.evaluate("window.__agendaBoard.rhythm().counts")
        rstate["bytes"] = 12345                                                      # old picture still in Drive: no counts, a note instead
        page.mouse.click(960, 1060); page.wait_for_timeout(200); page.click("#btnRhythm"); page.wait_for_timeout(400)
        page.click("#mCounts"); page.wait_for_timeout(200)
        c3 = page.evaluate("window.__agendaBoard.rhythm().counts")
        L = c1["counts"]["lefts"]
        ok = (c0["can"] and not c0["shown"] and c0["btn"] == "Show counts" and vis0 == "hidden"
              and c1["open"] and c1["counts"]["shown"] and vis1 == "visible" and c1["counts"]["btn"] == "Hide counts"
              and c1["counts"]["text"].startswith("1 ") and "(3)" in c1["counts"]["text"] and c1["counts"]["dim"] >= 1
              and L == sorted(L) and 0 < L[0] and L[-1] < c1["view"][0] and c1["counts"]["font"] >= 28
              and not c2["shown"] and "new rhythm pictures" in c3["text"] and c3["dim"] == 0 and rcalls.count("rhythm") >= 3)
        print(("PASS" if ok else "FAIL"), f"{'rhythm show counts':34s}" + ("" if ok else f" {c0} {vis0} {c1} {vis1} {c2} {c3} {rcalls}"))
        failures += 0 if ok else 1
        ctx.close()
        # 2.7.0: after the count-off a gold line moves through the rhythm once, in time; the metronome's beats follow the meter
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
        ctx.add_init_script(init + ";localStorage.setItem('agendaBoard.metro', JSON.stringify({bpm: 200, beats: 3}))")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body=slide_html))
        rstate["bytes"] = rbytes
        ctx.route("https://script.google.com/**", rhythm_script)
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{PORT}/index.html?test=2026-11-06T08:10:00&speed=1"); page.wait_for_timeout(300)
        P = lambda: page.evaluate("window.__agendaBoard.rhythm().play")
        page.click("#btnRhythm"); page.wait_for_timeout(700)
        p0 = P()
        page.click("#mCounts"); page.click("#mGo"); page.wait_for_timeout(700); p1 = P()        # 200 bpm: count-off = 1.2 s
        page.wait_for_timeout(1000); p2 = P()
        if shots_dir: page.screenshot(path=str(shots_dir / "rhythm_line.png"))
        page.wait_for_timeout(1500); p3 = P()
        page.wait_for_timeout(4000); p4 = P()                                                     # 16 beats = 4.8 s: done
        M4 = page.evaluate("window.__agendaBoard.metro()")                                        # 2.9.2: and the metronome stopped
        page.click("#mGo"); page.wait_for_timeout(1900); p5 = P()                                 # fresh count-off: line again
        page.click("#mGo"); page.wait_for_timeout(100); p6 = P()                                  # stop: line gone
        ok = (p0["beats"] == 4 and p0["tl"] == {"beats": 4, "length": 16, "onsets": p0["tl"]["onsets"]} and not p0["on"]
              and not p1["on"] and p2["on"] and p3["on"] and 0 < p2["left"] < p3["left"] and 0 <= p2["now"] < p3["now"]
              and not p4["on"] and p4["now"] == -1 and not M4["on"] and M4["title"].startswith("RHYTHM") and p5["on"] and not p6["on"])
        print(("PASS" if ok else "FAIL"), f"{'rhythm moving line + stops at end':34s}" + ("" if ok else f" {p0} {p1} {p2} {p3} {p4} {M4} {p5} {p6}"))
        failures += 0 if ok else 1
        # 2.10.0: 🎲 New rhythm: another picture of the same set + meter over the slide's card, its own counts/line; ↩ Today's goes back
        page.click("#mNew"); page.wait_for_timeout(600)
        n1 = page.evaluate("window.__agendaBoard.rhythm()")
        img_ok = page.evaluate("document.getElementById('rAltImg').complete && document.getElementById('rAltImg').naturalWidth === 1400")
        if shots_dir: page.screenshot(path=str(shots_dir / "rhythm_new.png"))
        page.click("#mNew"); page.wait_for_timeout(400); n2 = page.evaluate("window.__agendaBoard.rhythm()")
        page.click("#mGo"); page.wait_for_timeout(1900); pn = P(); page.click("#mGo")
        page.click("#mToday"); page.wait_for_timeout(300); n3 = page.evaluate("window.__agendaBoard.rhythm()")
        page.mouse.click(960, 1060); page.wait_for_timeout(200); page.click("#btnRhythm"); page.wait_for_timeout(500)
        n4 = page.evaluate("window.__agendaBoard.rhythm()")
        box, view = n1["counts"]["altBox"], n1["view"]
        ok = (n1["counts"]["name"].startswith("8th_4-4_") and n1["counts"]["name"] != "8th_4-4_004.png" and n1["counts"]["alt"] == n1["counts"]["name"]
              and img_ok and box and 0 < box[0] < view[0] * 0.06 and box[2] > view[0] * 0.9 and 0 <= box[1] and box[1] + box[3] <= view[1]
              and n2["counts"]["name"] not in (n1["counts"]["name"], "8th_4-4_004.png") and pn["on"] and pn["tl"]["length"] == 16
              and n3["counts"]["name"] == "8th_4-4_004.png" and n3["counts"]["altBox"] is None and not page.is_visible("#mToday")
              and n4["counts"]["name"] == "8th_4-4_004.png" and n4["counts"]["alt"] is None)
        print(("PASS" if ok else "FAIL"), f"{'new rhythm for practice':34s}" + ("" if ok else f" {n1['counts']} {img_ok} {view} {n2['counts']['name']} {pn} {n3['counts']} {n4['counts']['name']}"))
        failures += 0 if ok else 1
        # 2.13.0: Level + Time pickers (6/8 only for 8th)
        NM = lambda: page.evaluate("window.__agendaBoard.rhythm().counts.name")
        SEL = lambda: page.evaluate("[...document.querySelectorAll('#pLevel .sel, #pTime .sel')].map(b => b.dataset.v)")
        s0 = SEL()
        page.click("#pLevel button[data-v='6beg']"); page.wait_for_timeout(400); a1 = NM(); s1 = SEL()
        d68 = page.evaluate("document.querySelector(\"#pTime button[data-v='6/8']\").disabled")
        page.click("#pTime button[data-v='3/4']"); page.wait_for_timeout(400); a2 = NM()
        page.click("#mNew"); page.wait_for_timeout(400); a3 = NM()
        page.click("#pLevel button[data-v='8th']"); page.wait_for_timeout(400); a4 = NM()
        page.click("#pTime button[data-v='6/8']"); page.wait_for_timeout(400); a5 = NM(); b5 = page.evaluate("window.__agendaBoard.metro().beats")
        if shots_dir: page.screenshot(path=str(shots_dir / "rhythm_pick.png"))
        page.click("#pLevel button[data-v='7th']"); page.wait_for_timeout(400); a6 = NM()
        page.click("#mToday"); page.wait_for_timeout(300); a7 = NM(); s7 = SEL()
        ok = (s0 == ["8th", "4/4"] and a1.startswith("6beg_4-4_") and s1 == ["6beg", "4/4"] and d68 and a2.startswith("6beg_3-4_")
              and a3.startswith("6beg_3-4_") and a3 != a2 and a4.startswith("8th_3-4_") and a5.startswith("8th_6-8_") and b5 == 6
              and a6.startswith("7th_4-4_") and a7 == "8th_4-4_004.png" and s7 == ["8th", "4/4"])
        print(("PASS" if ok else "FAIL"), f"{'level + time pickers':34s}" + ("" if ok else f" {s0} {a1} {s1} {d68} {a2} {a3} {a4} {a5} {b5} {a6} {a7} {s7}"))
        failures += 0 if ok else 1
        page.click("#pTime button[data-v='4/4']"); page.click("#mToday"); page.wait_for_timeout(200)
        # 2.11.0: 🔊 Hear it plays the rhythm (tocks on the notes), then stops by itself
        page.click("#mHear"); page.wait_for_timeout(2500)
        h1 = page.evaluate("window.__agendaBoard.rhythm()"); ht = page.inner_text("#mHear"); gt = page.inner_text("#mGo")
        page.wait_for_timeout(4500); h2 = page.evaluate("window.__agendaBoard.rhythm()"); hm = page.evaluate("window.__agendaBoard.metro()")
        ok = (h1["play"]["on"] and h1["counts"]["hear"] and 0 < h1["counts"]["tocks"] < h1["play"]["tl"]["onsets"] and "Stop" in ht and "Count off" in gt
              and h2["counts"]["tocks"] == h2["play"]["tl"]["onsets"] and not hm["on"] and "Hear it" in page.inner_text("#mHear"))
        print(("PASS" if ok else "FAIL"), f"{'hear it':34s}" + ("" if ok else f" {h1['counts']} {ht} {gt} {h2['counts']} {hm}"))
        failures += 0 if ok else 1
        # 2.11.0: 🪜 speed ladder 188 → 196 by 8: two passes, each with a count-off; the tempo goes back to 188
        page.evaluate("window.__agendaBoard && 0"); page.click("#mFaster")                 # 200 is the max: use 188
        for _ in range(3): page.click("#mSlower")
        page.click("#mLadder"); page.click("#lSteps button[data-s='8']")
        for _ in range(12): page.click("#lLess")
        lh = page.inner_text("#lHelp")
        page.click("#lGo"); page.wait_for_timeout(2500); l1 = page.evaluate("window.__agendaBoard.rhythm().counts.ladder"); t1 = page.inner_text("#rTitle")
        page.wait_for_timeout(5800); l2 = page.evaluate("window.__agendaBoard.rhythm().counts.ladder"); t2 = page.inner_text("#rTitle")
        if shots_dir: page.screenshot(path=str(shots_dir / "rhythm_ladder.png"))
        page.wait_for_timeout(6500); l3 = page.evaluate("window.__agendaBoard.rhythm().counts.ladder"); m3 = page.evaluate("window.__agendaBoard.metro()")
        lh3 = page.inner_text("#lHelp")
        ok = ("188" in lh and "196" in lh and "2 passes" in lh and l1 == {"on": True, "pass": 1, "total": 2, "bpm": 188} and "188 BPM (1 OF 2)" in t1.upper()
              and l2["pass"] == 2 and l2["bpm"] == 196 and not l3["on"] and l3["bpm"] == 188 and not m3["on"] and "Ladder done" in lh3)
        print(("PASS" if ok else "FAIL"), f"{'speed ladder':34s}" + ("" if ok else f" {lh} {l1} {t1} {l2} {t2} {l3} {m3} {lh3}"))
        failures += 0 if ok else 1
        page.click("#lDone")
        # 2.9.2: Moving line Off (saved): the metronome still counts off and plays, no line
        page.click("#mLine"); page.wait_for_timeout(100)
        lbl = page.inner_text("#mLine")
        page.click("#mGo"); page.wait_for_timeout(1900); q1 = P(); m1 = page.evaluate("window.__agendaBoard.metro()")
        page.click("#mGo")
        pref = page.evaluate("JSON.parse(localStorage.getItem('agendaBoard.metro')).line")
        page.click("#mLine"); lbl2 = page.inner_text("#mLine")
        ok = "Off" in lbl and not q1["on"] and m1["on"] and pref is False and "On" in lbl2
        print(("PASS" if ok else "FAIL"), f"{'moving line switch':34s}" + ("" if ok else f" {lbl} {q1} {m1} {pref} {lbl2}"))
        failures += 0 if ok else 1
        ctx.close()
        # 2.9.0: Bluetooth speaker delay: the line (and dots) wait for the sound; the tap test measures it
        def line_at(delay_ms, at_ms):
            c = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
            c.add_init_script(init.replace("closingUrl:", "audioDelay: %d, closingUrl:" % delay_ms) + ";localStorage.setItem('agendaBoard.metro', JSON.stringify({bpm: 200, beats: 4}))")
            c.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body=slide_html))
            c.route("https://script.google.com/**", rhythm_script)
            pg = c.new_page()
            pg.goto(f"http://127.0.0.1:{PORT}/index.html?test=2026-11-06T08:10:00&speed=1"); pg.wait_for_timeout(300)
            pg.click("#btnRhythm"); pg.wait_for_timeout(700)
            out = [pg.evaluate("window.__agendaBoard.metro()")]
            pg.click("#mGo")
            last = 0
            for t in at_ms:
                pg.wait_for_timeout(t - last); last = t
                out.append(pg.evaluate("window.__agendaBoard.rhythm().play.on"))
            return c, pg, out
        c, _, o0 = line_at(0, [1600]); c.close()
        c, _, o3 = line_at(300, [1600, 2100]); c.close()
        ok = o0[0]["delay"] == 0 and o0[1] and o3[0]["delay"] == 300 and o3[0]["delayText"] == "300" and not o3[1] and o3[2]
        print(("PASS" if ok else "FAIL"), f"{'speaker delay holds the line':34s}" + ("" if ok else f" {o0} {o3}"))
        failures += 0 if ok else 1
        c, pg, _ = line_at(0, [])
        pg.click("#mGo"); pg.wait_for_timeout(100)                                     # stop the count-off from line_at
        pg.click("#mDelay"); pg.wait_for_timeout(100)
        for _ in range(3): pg.click("#dMore")
        m1 = pg.evaluate("window.__agendaBoard.metro()")
        pg.click("#dZero")
        if shots_dir: pg.screenshot(path=str(shots_dir / "speaker_delay.png"))
        pg.dispatch_event("#dTap", "pointerdown"); pg.wait_for_timeout(150)          # starts the test (metronome on)
        pg.evaluate("""() => { const done = new Set();
          const tick = () => { const m = window.__agendaBoard.metro(); if (!m.test) return;
            m.clicks.forEach(c => { if (done.has(c)) return; done.add(c);
              setTimeout(() => document.getElementById('dTap').dispatchEvent(new PointerEvent('pointerdown', {bubbles: true})), Math.max(0, c + 170 - performance.now())); });
            setTimeout(tick, 100); }; tick(); }""")
        pg.wait_for_timeout(4500)
        m2 = pg.evaluate("window.__agendaBoard.metro()")
        saved = pg.evaluate("JSON.parse(localStorage.getItem('agendaBoard.settings')).audioDelay")
        ok = m1["delay"] == 30 and not m2["test"] and not m2["on"] and 140 <= m2["delay"] <= 200 and saved == m2["delay"] and "Measured" in pg.inner_text("#dHelp")
        print(("PASS" if ok else "FAIL"), f"{'speaker delay tap test':34s}" + ("" if ok else f" {m1['delay']} {m2} {saved}"))
        failures += 0 if ok else 1
        if shots_dir: pg.screenshot(path=str(shots_dir / "speaker_delay_done.png"))
        c.close()
        # without a closing link there is no counts button
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        page = ctx.new_page(); page.clock.install(time="2026-11-06T08:10:00")
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300); page.click("#btnRhythm"); page.wait_for_timeout(200)
        ok = (not page.evaluate("window.__agendaBoard.rhythm().counts.can") and not page.is_visible("#mCounts"))
        print(("PASS" if ok else "FAIL"), "rhythm counts need the closing link")
        failures += 0 if ok else 1
        ctx.close()

        # 🌍 World map: button opens map/ full screen; songs, search, country cards; ✕ inside the map closes it; class change closes it
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{PORT}/index.html?test=2026-11-06T08:10:00&speed=1"); page.wait_for_timeout(400)
        vis = avail(page, "#btnMap")
        more_click(page, "#btnMap"); page.wait_for_timeout(200)
        fr = page.frame_locator("#mapFrame")
        mf = None
        for _ in range(40):
            mf = next((f for f in page.frames if "/map/" in f.url), None)
            if mf and mf.evaluate("!!window.__map"): break
            page.wait_for_timeout(150)
        n = mf.evaluate("window.__map.songs.length")
        mf.evaluate("window.__map.pickSong(window.__map.songs.find(s => s.n === '116'))"); page.wait_for_timeout(300)
        card = mf.inner_text("#cardBody")
        mf.fill("#search", "dreidel"); page.wait_for_timeout(100); res = mf.inner_text("#results")
        mf.evaluate("window.__map.pickCountry('Japan')"); page.wait_for_timeout(200); jp = mf.inner_text("#cardBody")
        mf.evaluate("window.__map.setMode('mystery')"); page.wait_for_timeout(200)
        my = mf.evaluate("window.__map.mystery()"); clues = mf.inner_text("#mClues")
        hidden = all(w.lower() not in c["t"].lower() for c in my["clues"] for w in [my["name"]])
        if shots_dir: page.screenshot(path=str(shots_dir / "map_mystery.png"))
        mf.evaluate("window.__map.setMode('map')")
        open1 = page.evaluate("document.getElementById('mapView').classList.contains('open')")
        # 2.4.2: the Close button stays on screen at narrower board sizes too
        closeFits = []
        for vw in (1920, 1366, 1024):
            page.set_viewport_size({"width": vw, "height": 768}); page.wait_for_timeout(250)
            closeFits.append(mf.evaluate("(() => { const r = document.getElementById('close').getBoundingClientRect(); return r.width > 0 && r.x >= 0 && r.right <= innerWidth; })()"))
        page.set_viewport_size({"width": 1920, "height": 1080}); page.wait_for_timeout(250)
        if not all(closeFits): print("FAIL", f"{'map: Close button on screen':34s} {closeFits}"); failures += 1
        else: print("PASS", f"{'map: Close button on screen':34s}")
        mf.click("#close"); page.wait_for_timeout(200)
        open2 = page.evaluate("document.getElementById('mapView').classList.contains('open')")
        more_click(page, "#btnMap"); page.wait_for_timeout(200)
        page.close(); page = ctx.new_page(); page.clock.install(time="2026-11-06T10:10:00")         # 3rd block
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(300)
        more_click(page, "#btnMap"); page.wait_for_timeout(200)
        o3a = page.evaluate("document.getElementById('mapView').classList.contains('open')")
        page.clock.fast_forward("00:15:00"); page.wait_for_timeout(300)                              # 10:25 -> 4th block
        open3 = page.evaluate("document.getElementById('mapView').classList.contains('open')")
        ok = (vis and n >= 60 and "Vienna" in card and "Beethoven" in card and "miles" in card and "The Dreidel Song" in res
              and "Konnichiwa" in jp and "The Frog's Song" in jp and len(my["clues"]) == 4 and hidden and open1 and not open2 and o3a and not open3)
        print(("PASS" if ok else "FAIL"), f"{'world map':34s}" + ("" if ok else f" {vis} {n} {card[:80]!r} {res[:60]!r} {jp[:60]!r} {my} {open1} {open2} {o3a} {open3} {page.evaluate('window.__agendaBoard.shown()')}"))
        failures += 0 if ok else 1
        ctx.close()
        # 2.31.0 🎵/🔊 Articulation / Dynamics of the day: trainer (../articulation-dynamics/) in board mode, full screen.
        # The trainer lives in another repo, so a stub page stands in for it here (it records its URL and can post "close").
        STUB = ("<!doctype html><title>trainer stub</title><button id='back' onclick=\"parent.postMessage({artDyn:'close'},'*')\">Back</button>"
                "<script>window.__loads=(window.__loads||0)+1;</script>")
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
        ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
        ctx.route("**/articulation-dynamics/**", lambda r: r.fulfill(status=200, content_type="text/html", body=STUB))
        page = ctx.new_page(); page.clock.install(time="2026-11-06T10:10:00")                     # Fri, 3rd Block
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(400)
        vis = avail(page, "#btnArtic"); lab = page.inner_text("#btnArtic")
        more_click(page, "#btnArtic"); page.wait_for_timeout(300)
        src = page.get_attribute("#adFrame", "src") or ""
        open1 = page.evaluate("document.getElementById('adView').classList.contains('open')")
        sf = next((f for f in page.frames if "articulation-dynamics" in f.url), None)
        full = sf.url if sf else ""
        sf.click("#back"); page.wait_for_timeout(200)
        open2 = page.evaluate("document.getElementById('adView').classList.contains('open')")
        more_click(page, "#btnArtic"); page.wait_for_timeout(200)                                          # reopen: same page, not reloaded
        kept = (page.get_attribute("#adFrame", "src") == src) and sf.evaluate("window.__loads") == 1
        page.clock.fast_forward("00:15:00"); page.wait_for_timeout(400)                              # 10:25 -> 4th Block
        open3 = page.evaluate("document.getElementById('adView').classList.contains('open')")
        unloaded = page.get_attribute("#adFrame", "src") is None
        more_click(page, "#btnArtic"); page.wait_for_timeout(200)
        src4 = page.get_attribute("#adFrame", "src") or ""
        page.keyboard.press("Escape"); page.wait_for_timeout(100)
        esc = not page.evaluate("document.getElementById('adView').classList.contains('open')")
        if shots_dir: page.screenshot(path=str(shots_dir / "artic_button.png"))
        # 2.31.1: the board's Speaker delay rides along so the trainer's cursor waits for the sound
        page.evaluate("window.__agendaBoard.settings().audioDelay = 280"); page.clock.fast_forward("00:00:01")
        more_click(page, "#btnArtic"); page.wait_for_timeout(200)
        dsrc = page.get_attribute("#adFrame", "src") or ""
        page.keyboard.press("Escape")
        if "&delay=280" not in dsrc: print("FAIL", f"{'articulation: speaker delay':34s} {dsrc!r}"); failures += 1
        else: print("PASS", f"{'articulation: speaker delay':34s}")
        page.close(); page = ctx.new_page(); page.clock.install(time="2026-11-06T08:50:00")         # between classes: welcome
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(400)
        welcomeHidden = not avail(page, "#btnArtic")
        page.close(); page = ctx.new_page(); page.clock.install(time="2026-11-09T13:00:00")         # Mon, 6th Block
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(400)
        lab6 = page.inner_text("#btnArtic"); more_click(page, "#btnArtic"); page.wait_for_timeout(200)
        src6 = page.get_attribute("#adFrame", "src") or ""
        page.close(); page = ctx.new_page(); page.clock.install(time="2026-11-10T13:00:00")         # Tue = IF day = Band Ninja
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(400)
        ninjaHidden = not avail(page, "#btnArtic")
        ok = (vis and "Dynamics" in lab and open1 and "articulation-dynamics/index.html?board=1&mode=dyn&lvl=7th" in src
              and "seed=2026-11-06%7C7th" in src and "/articulation-dynamics/" in full and not open2 and kept and not open3 and unloaded
              and src4 == src and esc and welcomeHidden and "Articulation" in lab6 and "mode=art&lvl=6int" in src6 and ninjaHidden)
        print(("PASS" if ok else "FAIL"), f"{'articulation / dynamics of the day':34s}" + ("" if ok else
              f" {vis} {lab!r} {open1} {src!r} {full!r} {open2} {kept} {open3} {unloaded} {src4==src} {esc} {welcomeHidden} {lab6!r} {src6!r} {ninjaHidden}"))
        failures += 0 if ok else 1
        ctx.close()

        # the Content Pool sheet's map tabs win over the built-in list (a=map)
        def map_script(route):
            q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
            body = {"ok": True, "songs": [{"Book #": "999", "Title": "Test Tune", "Book says": "Made-up Folk Song", "Country": "Peru", "Place": "", "Lat": "", "Lon": "",
                      "Composer": "", "Fun fact": "Only in the test.", "YouTube link": "https://youtu.be/abcdefghijk", "Show": ""},
                     {"Book #": "1000", "Title": "Hidden Tune", "Country": "Peru", "Show": "No"}],
                    "composers": [], "countries": [{"Country": "Peru", "Known for": "Test llamas", "Fun fact": "", "Music fact": ""}]} if q.get("a") == "map" else {"ok": True, "config": {}}
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=_json.dumps(body))
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
        ctx.add_init_script("localStorage.setItem('agendaBoard.settings', JSON.stringify({closingUrl: 'https://script.google.com/macros/s/X/exec?k=KEY'}))")
        ctx.route("https://script.google.com/**", map_script)
        page = ctx.new_page(); page.goto(f"http://127.0.0.1:{PORT}/map/"); page.wait_for_function("!!window.__map", timeout=8000)
        songs = page.evaluate("window.__map.songs.map(s => s.title)")
        page.evaluate("window.__map.pickCountry('Peru')"); peru = page.inner_text("#cardBody")
        page.evaluate("window.__map.pickSong(window.__map.songs[0])"); listen = page.is_visible("[data-play]")
        ok = songs == ["Test Tune"] and "Test llamas" in peru and "Machu Picchu" in peru and listen
        print(("PASS" if ok else "FAIL"), f"{'world map from the sheet':34s}" + ("" if ok else f" {songs} {peru[:120]!r} {listen}"))
        failures += 0 if ok else 1
        ctx.close()

        # country-name check (11/10): friendly names / odd spacing land on the map; names it can't place are listed in
        # window.__map.unmatched (never on screen); every name in tools/map/names.js (the sheet's "Map Names" list) lands
        import subprocess
        all_names = _json.loads(subprocess.run(["node", str(ROOT / "tools" / "map" / "names.js"), "--json"], capture_output=True, text=True, check=True).stdout)
        def names_ctx(songs_rows, composers=(), countries=()):
            def h(route):
                q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
                body = {"ok": True, "songs": list(songs_rows), "composers": list(composers), "countries": list(countries)} if q.get("a") == "map" else {"ok": True, "config": {}}
                route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=_json.dumps(body))
            c = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
            c.add_init_script("localStorage.setItem('agendaBoard.settings', JSON.stringify({closingUrl: 'https://script.google.com/macros/s/X/exec?k=KEY'}))")
            c.route("https://script.google.com/**", h)
            pg = c.new_page(); pg.goto(f"http://127.0.0.1:{PORT}/map/"); pg.wait_for_function("!!window.__map", timeout=8000)
            return c, pg
        rows = [{"Book #": str(i), "Title": t, "Country": c} for i, (t, c) in enumerate([("Merengue", "Dominican Republic"), ("Spacey", " japan "),
                ("Coast", "Ivory Coast"), ("Yankee", "USA"), ("Wardrobe", "Narnia"), ("Lion City", "Singapore")])]
        ctx, page = names_ctx(rows, composers=[{"Composer": "Nobody", "Country": "Atlantis"}],
                              countries=[{"Country": "ivory coast", "Known for": "Test cocoa"}])
        got = page.evaluate("window.__map.songs.map(s => s.title + '=' + s.country)")
        un = page.evaluate("window.__map.unmatched")
        page.evaluate("window.__map.pickCountry(\"Côte d'Ivoire\")"); civ = page.inner_text("#cardBody")
        body = page.inner_text("body")
        ok = (got == ["Merengue=Dominican Rep.", "Spacey=Japan", "Coast=Côte d'Ivoire", "Yankee=United States of America"]
              and un == ["Map Songs: Narnia", "Map Songs: Singapore", "Map Composers: Atlantis"]
              and "Test cocoa" in civ and "Narnia" not in body and "Atlantis" not in body)
        print(("PASS" if ok else "FAIL"), f"{'map country names':34s}" + ("" if ok else f" {got} {un} {civ[:80]!r}"))
        failures += 0 if ok else 1
        ctx.close()
        ctx, page = names_ctx([{"Book #": str(i), "Title": "T" + str(i), "Country": n} for i, n in enumerate(all_names)])
        n_in = page.evaluate("window.__map.songs.length"); un = page.evaluate("window.__map.unmatched")
        ok = len(all_names) > 200 and n_in == len(all_names) and un == []
        print(("PASS" if ok else "FAIL"), f"{'map: every Map Names name lands':34s}" + ("" if ok else f" {len(all_names)} {n_in} {un[:5]}"))
        failures += 0 if ok else 1
        ctx.close()

        # 2.3.0 map: concert music (sheet rows with Book # "Concert" + Ensemble), Book/Concert filter, deep links, today's list,
        # class passport (a=passport), Mystery team scoring, Caribbean badges pushed apart so each is tappable
        PASS = {"1st": [{"title": "Joy", "n": "Concert", "country": "USA", "date": "2026-11-10", "how": "concert"}],
                "3rd": [{"title": "Theme from “The Nutcracker”", "n": "72", "country": "Russia", "date": "", "how": "start"},
                        {"title": "Carnival of Venice", "n": "66", "country": "Italy", "date": "", "how": "start"},
                        {"title": "Abundant Joy", "n": "Concert", "country": "United States of America", "date": "2026-11-10", "how": "concert"}],
                "4th": [], "6th": [], "7th": []}
        def m23(route):
            q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
            if q.get("a") == "map":
                base = _json.loads((ROOT / "map" / "data.json").read_text(encoding="utf-8"))
                rows = [{"Book #": s_["n"], "Title": s_["title"], "Book says": s_["label"], "Country": s_["country"], "Place": s_.get("place", ""),
                         "Lat": s_.get("lat", ""), "Lon": s_.get("lon", ""), "Composer": s_.get("composer", ""), "Fun fact": s_.get("fact", ""), "YouTube link": s_.get("yt", "")} for s_ in base["songs"]]
                rows += [{"Book #": "Concert", "Title": "Abundant Joy", "Book says": "Adrian B. Sims", "Country": "United States of America", "Place": "Seattle, Washington",
                          "Lat": "47.61", "Lon": "-122.33", "Composer": "Adrian B. Sims", "Ensemble": "7th Grade Band"},
                         {"Book #": "Concert", "Title": "March of the Frost Giants", "Book says": "Randall D. Standridge", "Country": "Norway", "Place": "Jotunheimen, Norway",
                          "Lat": "61.6", "Lon": "8.3", "Ensemble": "8th Grade Band"},
                         {"Book #": "901", "Title": "Made-up Haiti Tune", "Country": "Haiti"}, {"Book #": "902", "Title": "Made-up Merengue", "Country": "Dominican Republic"},
                         {"Book #": "72", "Title": "Made-up Book Two Tune", "Country": "Japan", "Book": "2"},
                         {"Book #": "143", "Title": "Made-up Grand March", "Country": "Egypt", "Book": "2"}]
                body = {"ok": True, "songs": rows, "composers": [{"Composer": "Adrian B. Sims", "Years": "born 2000", "Born year": "2000", "Era": "Today", "Country": "USA"}], "countries": []}
            elif q.get("a") == "passport":
                body = {"ok": True, "blocks": PASS}
            elif q.get("a") == "today":
                body = {"ok": True, "block": q.get("block"), "songs": [{"key": "72", "title": "x"}, {"key": "Abundant Joy", "title": "Abundant Joy"}] if q.get("block") == "3rd" else []}
            else:
                body = {"ok": True, "config": {}}
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=_json.dumps(body))
        def m23_ctx():
            c = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
            c.add_init_script("localStorage.setItem('agendaBoard.settings', JSON.stringify({closingUrl: 'https://script.google.com/macros/s/X/exec?k=KEY'}))")
            c.route("https://script.google.com/**", m23)
            c.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
            return c
        ctx = m23_ctx(); page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{PORT}/map/?song=72"); page.wait_for_function("!!window.__map", timeout=8000); page.wait_for_timeout(300)
        deep = page.inner_text("#cardBody")
        page.evaluate("window.__map.pickSong(window.__map.songs.find(s => s.title === 'Abundant Joy'))"); page.wait_for_timeout(200)
        conc = page.inner_text("#cardBody")
        page.evaluate("window.__map.setMode('map')"); page.click("#setBar [data-set=concert]"); page.wait_for_timeout(200)
        onlyC = sorted(b["name"].split(":")[0] for b in page.evaluate("window.__map.badges()"))
        page.click("#setBar [data-set=book]"); page.wait_for_timeout(200)
        bookN = page.evaluate("window.__map.badges().length"); hasNo = any(b["name"].startswith("Norway") for b in page.evaluate("window.__map.badges()"))
        page.click("#setBar [data-set=all]"); page.click("#zHome"); page.wait_for_timeout(1000)
        import re as _re
        pos = {b["name"].split(":")[0]: tuple(map(float, _re.findall(r"-?[\d.]+", b["t"])[:2])) for b in page.evaluate("window.__map.badges()")}
        car = [pos[k] for k in ("Haiti", "Dominican Rep.", "Puerto Rico", "Jamaica") if k in pos]
        apart = len(car) == 4 and all(((a[0]-b[0])**2 + (a[1]-b[1])**2) ** .5 >= 33 for i, a in enumerate(car) for b in car[i+1:])
        page.evaluate("window.__map.show({today: ['72', 'Abundant Joy', 'nope'], block: '3rd'})"); page.wait_for_timeout(300)
        today = page.inner_text("#cardBody")
        deep, conc, today = deep.lower(), conc.lower(), today.lower()
        ok = ("nutcracker" in deep and "no. 72" in deep and "our concert music" in conc and "7th grade band" in conc
              and onlyC == ["Norway", "United States of America"] and not hasNo and bookN >= 20 and apart
              and "today in 3rd block" in today and "abundant joy" in today and "nutcracker" in today and "2 countries" in today)
        print(("PASS" if ok else "FAIL"), f"{'map: concert, links, today':34s}" + ("" if ok else f" {deep[:60]!r} {conc[:80]!r} {onlyC} {hasNo} {bookN} {car} {today[:120]!r}"))
        failures += 0 if ok else 1
        # 2.4.0 Book 2: "2-72" finds Book 2 No. 72 (plain 72 stays Book 1), its own filter button, its own list on the country card
        page.evaluate("window.__map.show({song: '2-72'})"); page.wait_for_timeout(300); b2card = page.inner_text("#cardBody").lower()
        page.evaluate("window.__map.setMode('map')"); page.click("#setBar [data-set=book2]"); page.wait_for_timeout(200)
        only2 = sorted(b["name"].split(":")[0] for b in page.evaluate("window.__map.badges()"))
        page.click("#setBar [data-set=book]"); page.wait_for_timeout(200)
        egInB1 = any(b["name"].startswith("Egypt") for b in page.evaluate("window.__map.badges()"))
        page.click("#setBar [data-set=all]"); page.wait_for_timeout(200)
        page.evaluate("window.__map.pickCountry ? window.__map.pickCountry('Japan') : null"); page.wait_for_timeout(200)
        jp = page.evaluate("(() => { const s = window.__map.songs.filter(x => x.country === 'Japan'); return s.map(x => x.book + ':' + x.n); })()")
        f143 = page.evaluate("(() => { window.__map.show({today: ['2-143', '72']}); return document.getElementById('cardBody').innerText; })()")
        ok = ("made-up book two tune" in b2card and "no. 72 · tradition of excellence 2" in b2card and only2 == ["Egypt", "Japan"] and not egInB1
              and "2:72" in jp and "1:" + next(x for x in jp if x.startswith("1:")).split(":")[1] in jp
              and "Made-up Grand March" in f143 and "Nutcracker" in f143 and "B2·143" in f143)
        print(("PASS" if ok else "FAIL"), f"{'map: Book 2':34s}" + ("" if ok else f" {b2card[:80]!r} {only2} {egInB1} {jp} {f143[:120]!r}"))
        failures += 0 if ok else 1
        # 2.4.1 U.S. state lines: one path over the land, no clicks, survives a redraw (resize)
        try: page.wait_for_function("document.querySelectorAll('path.states').length >= 1", timeout=8000)
        except Exception: pass
        st = {"n": 0}
        if page.evaluate("!!document.querySelector('path.states')"): st = page.evaluate("(() => { const p = document.querySelector('path.states'); return { n: document.querySelectorAll('path.states').length, d: (p.getAttribute('d') || '').length, pe: getComputedStyle(p).pointerEvents, last: p === p.parentNode.lastElementChild }; })()")
        page.set_viewport_size({"width": 1600, "height": 900}); page.wait_for_timeout(500)
        st2 = page.evaluate("document.querySelectorAll('path.states').length"); page.set_viewport_size({"width": 1920, "height": 1080}); page.wait_for_timeout(400)
        ok = st["n"] == 1 and st["d"] > 2000 and st["pe"] == "none" and st["last"] and st2 == 1
        print(("PASS" if ok else "FAIL"), f"{'map: U.S. state lines':34s}" + ("" if ok else f" {st} {st2}"))
        failures += 0 if ok else 1
        # passport (the clock is pinned: the fixture's concert is 2026-11-10, and NEW means "in the last 7 days" — with the real
        # clock this check started failing on 11/17. 22:03 ET = the next day in UTC: 11/10 must still be NEW by the local calendar.)
        page.clock.set_fixed_time("2026-11-17T22:03:00-05:00")
        page.goto(f"http://127.0.0.1:{PORT}/map/?mode=passport&block=3rd"); page.wait_for_function("!!window.__map", timeout=8000); page.wait_for_timeout(600)
        pp = page.evaluate("window.__map.passport()"); cnt = page.inner_text("#passCount"); lst = page.inner_text("#passList")
        stampOn = page.evaluate("Array.from(document.querySelectorAll('path.land.stamp')).map(p => p.querySelector('title').textContent).sort()")
        dimN = page.evaluate("document.querySelectorAll('path.land.unstamp').length")
        page.click("#passList [data-pc=Italy]"); page.wait_for_timeout(300); itc = page.inner_text("#cardBody")
        page.click("#passBlocks [data-pb='1st']"); page.wait_for_timeout(200)
        cnt1 = page.inner_text("#passCount"); remembered = page.evaluate("localStorage.getItem('agendaMap.passBlock')")
        if shots_dir: page.screenshot(path=str(shots_dir / "map_passport.png"))
        ok = (pp["block"] == "3rd" and stampOn == ["Italy", "Russia", "United States of America"] and dimN > 100 and "3 countries" in cnt and "♪ 3 songs" in cnt
              and "NEW" in lst and "3rd block played (1)" in itc.lower() and "Carnival of Venice" in itc and "1 country" in cnt1 and remembered == "1st")
        print(("PASS" if ok else "FAIL"), f"{'map: class passport':34s}" + ("" if ok else f" {stampOn} {dimN} {cnt!r} {lst!r} {itc[:80]!r} {cnt1!r} {remembered}"))
        failures += 0 if ok else 1
        page.clock.set_fixed_time("2026-11-18T09:00:00-05:00"); page.reload(); page.wait_for_function("!!window.__map", timeout=8000); page.wait_for_timeout(400)
        page.click("#passBlocks [data-pb='3rd']"); page.wait_for_timeout(200); lst8 = page.inner_text("#passList")
        ok = "NEW" not in lst8 and "USA" in lst8
        print(("PASS" if ok else "FAIL"), f"{'map: passport NEW ends after 7 days':34s}" + ("" if ok else f" {lst8!r}"))
        failures += 0 if ok else 1
        # mystery teams: 1 clue = 4 points, 2 clues = 3; tapping a team reveals; scores kept for today
        page.evaluate("window.__map.setMode('mystery')"); page.wait_for_timeout(200)
        page.click("#mTeams [data-tn='3']"); page.click("#mTeams [data-team='1']"); page.wait_for_timeout(200)
        s1 = page.evaluate("window.__map.teams().scores.slice()"); rev = page.evaluate("window.__map.mystery().revealed")
        page.click("#mTeams [data-team='0']"); s1b = page.evaluate("window.__map.teams().scores.slice()")   # after reveal: no points
        page.click("#mNew"); page.click("#mNext"); page.wait_for_timeout(100); pts = page.inner_text("#mTeams .pts")
        page.click("#mTeams [data-team='2']"); s2 = page.evaluate("window.__map.teams().scores.slice()")
        page.reload(); page.wait_for_function("!!window.__map", timeout=8000); kept = page.evaluate("window.__map.teams()")
        if shots_dir: page.evaluate("window.__map.setMode('mystery')"); page.screenshot(path=str(shots_dir / "map_teams.png"))
        ok = s1 == [0, 4, 0, 0] and rev and s1b == s1 and "= 3 points" in pts and s2 == [0, 4, 3, 0] and kept["n"] == 3 and kept["scores"] == [0, 4, 3, 0]
        print(("PASS" if ok else "FAIL"), f"{'map: mystery teams':34s}" + ("" if ok else f" {s1} {rev} {s1b} {pts!r} {s2} {kept}"))
        failures += 0 if ok else 1
        ctx.close()
        # board: 3rd Block agenda asks a=today -> gold "🌍 Today's music (2)"; it opens the map on that list
        ctx = m23_ctx(); page = ctx.new_page(); page.clock.install(time="2026-11-11T10:00:00")   # Wednesday: 3rd Block 9:29-10:20 (Tuesday IF = Band Ninja: no extras)
        page.goto(f"http://127.0.0.1:{PORT}/index.html"); page.wait_for_timeout(800)
        lab = page.inner_text("#btnMap"); gold = page.evaluate("document.getElementById('btnMap').classList.contains('has-today')")
        more_click(page, "#btnMap"); mf = None
        for _ in range(60):
            mf = next((f for f in page.frames if "/map/" in f.url), None)
            if mf and mf.evaluate("!!window.__map"): break
            page.wait_for_timeout(150)
        page.wait_for_timeout(400)
        src = page.evaluate("document.getElementById('mapFrame').getAttribute('src')"); tc = mf.inner_text("#cardBody")
        ok = lab.strip() == "🌍 Today's music (2)" and gold and "today=72%7CAbundant%20Joy" in src and "block=3rd" in src and "today in 3rd block" in tc.lower()
        print(("PASS" if ok else "FAIL"), f"{'board: today\'s music button':34s}" + ("" if ok else f" {lab!r} {gold} {src} {tc[:80]!r} {page.evaluate('window.__agendaBoard.shown()')}"))
        failures += 0 if ok else 1
        ctx.close()

        # Welcome screen pass-offs this week, and the pass-off line count on Band Ninja days (counts only)
        def stats_script(route):
            q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
            if q.get("a") == "stats":
                body = {"ok": True, "quarter": "Q2", "blocks": [{"block": b, "week": w, "quarter": qq, "today": 0}
                        for b, w, qq in [("1st", 14, 61), ("3rd", 9, 40), ("4th", 17, 52), ("6th", 6, 22), ("7th", 3, 15)]]}
            elif q.get("a") == "line":
                body = {"ok": True, "block": q.get("block"), "waiting": 4, "passedToday": 11}
            else:
                body = {"ok": True, "config": {}}
            route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=_json.dumps(body))
        def stats_ctx(t):
            c = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
            c.add_init_script(init)
            c.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body='<body style="background:#1f2a44"></body>'))
            c.route("https://script.google.com/**", stats_script)
            pg = c.new_page(); pg.clock.install(time=t); pg.goto(f"http://127.0.0.1:{PORT}/index.html"); pg.wait_for_timeout(300)
            pg.clock.fast_forward("00:03"); pg.wait_for_timeout(500)
            return c, pg
        ctx, page = stats_ctx("2026-11-06T12:00:00")          # lunch: welcome
        st = page.evaluate("window.__agendaBoard.stats()")
        lead = page.inner_text("#stats .st.lead b")
        if shots_dir: page.mouse.click(5, 5); page.wait_for_timeout(800); page.screenshot(path=str(shots_dir / "welcome_stats.png"))
        ctx.close()
        ctx, page = stats_ctx("2026-11-10T10:00:00")          # IF Tuesday 3rd: Band Ninja slide
        ln = page.evaluate("window.__agendaBoard.stats()")["line"]
        if shots_dir: page.screenshot(path=str(shots_dir / "line_pill.png"))
        ctx.close()
        ok = st["shown"] and "PASS-OFFS THIS WEEK" in st["text"] and lead == "4TH BLOCK" and "Q2: 61" in st["text"] \
            and ln == "4 WAITING 11 PASSED TODAY"
        print(("PASS" if ok else "FAIL"), f"{'welcome stats + line count':34s}" + ("" if ok else f" {st} {lead!r} {ln!r}"))
        failures += 0 if ok else 1
        browser.close()

    httpd.shutdown()
    total = _RESULTS[0]   # every PASS/FAIL line printed (was a hand-kept sum that fell behind)
    print(f"\n{total - failures}/{total} passed")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
