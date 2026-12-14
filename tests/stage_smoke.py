"""Concert display (stage.html + stage-remote.html), 12/9/2026.

Fakes the clock (pre-show at 5:42 PM, concert at 6:20 PM) and checks: pre-show title card with countdown, the loop moves on
to the program cards with the footer countdown, concert time = scenery only, clicker keys step through the show (Up next →
Now playing → …), Back, Scenery only, Auto, jump from the Program list, F5 doesn't reload, the phone remote over
?peerfake=1 drives the board and gets its state, a reload keeps the place, no page errors.
Run:  python3 tools/stage/build_stage.py && python3 tests/stage_smoke.py [--shots DIR]
"""
import http.server, socketserver, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PORT = 8791


class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass


def clock(iso):
    # Date frozen-offset to the given local time (it keeps running from there)
    return """(() => { const R = Date, off = new R('%s').getTime() - R.now();
      class F extends R { constructor(...a) { if (a.length) super(...a); else super(R.now() + off); } static now() { return R.now() + off; } }
      window.Date = F; window.__stageNoFull = true; })();""" % iso


results = []
def check(label, ok, detail=""):
    results.append(ok)
    print(("PASS" if ok else "FAIL"), f"{label:52s}" + ("" if ok else f" {detail}"))


def main():
    shots = None
    if "--shots" in sys.argv:
        shots = Path(sys.argv[sys.argv.index("--shots") + 1]); shots.mkdir(parents=True, exist_ok=True)
    def shot(page, name):
        if shots: page.screenshot(path=str(shots / f"{name}.png"))
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), Quiet)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{PORT}/"
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chromium")

        def ctx_at(iso, size=(1920, 1080)):
            c = browser.new_context(viewport={"width": size[0], "height": size[1]}, timezone_id="America/New_York")
            c.add_init_script(clock(iso))
            return c

        errs = []
        # ---------- pre-show ----------
        c = ctx_at("2026-12-09T17:42:00")
        pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base + "stage.html?peerfake=1"); pg.wait_for_timeout(2500)
        key = pg.evaluate("__stage.curKey()")
        check("pre-show starts on the title card", key == "title", key)
        cd = pg.locator(".card.on [data-cd]").inner_text() if pg.locator(".card.on [data-cd]").count() else ""
        check("title card counts down to 6:00", cd.startswith("17:") or cd.startswith("18:"), cd)
        check("no corner wordmark in pre-show", "on" not in (pg.get_attribute("#mark", "class") or ""))
        check("title card has the program QR code", pg.locator(".card.on .qrBox svg").count() == 1)
        shot(pg, "1_preshow_title")
        for _ in range(30):
            if pg.evaluate("__stage.curKey()") != "title": break
            pg.wait_for_timeout(1000)
        check("pre-show loop moves on to the program", pg.evaluate("__stage.curKey()") == "prog0", pg.evaluate("__stage.curKey()"))
        pg.wait_for_timeout(1600)
        check("footer countdown shows on info cards", "begins in" in pg.inner_text("#foot") and "on" in pg.get_attribute("#foot", "class"))
        shot(pg, "2_preshow_prog0")
        for key in ("prog1", "prog2", "prog3", "etq", "guest"):
            pg.evaluate("__stage.preshowTo('%s')" % key); pg.wait_for_timeout(1700)
            shot(pg, "3_preshow_" + key)
        c.close()

        # ---------- concert time, clicker ----------
        c = ctx_at("2026-12-09T18:20:00")
        pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base + "stage.html?peerfake=1"); pg.wait_for_timeout(2000)
        v = pg.evaluate("__stage.view().phase")
        check("after 6:00 auto = concert scenery", v == "concert" and pg.evaluate("__stage.curKey()") is None, v)
        check("corner wordmark during the concert", "on" in (pg.get_attribute("#mark", "class") or ""))
        shot(pg, "6_concert_aurora")
        pg.keyboard.press("PageDown"); pg.wait_for_timeout(1800)
        check("clicker Next = Up next: 6th Beginning", pg.evaluate("__stage.curKey()") == "stage0")
        check("Up next card lists its pieces", "Hot Cross Buns" in pg.inner_text(".card.on"))
        shot(pg, "7_up_next")
        pg.keyboard.press("PageDown"); pg.wait_for_timeout(1800)
        check("Next again = Now playing Hot Cross Buns", pg.evaluate("__stage.curKey()") == "piece0-0" and "Hot Cross Buns" in pg.inner_text(".card.on"))
        shot(pg, "8_now_playing")
        big = pg.evaluate("(() => { const r = document.querySelector('.card.on .fit').getBoundingClientRect(); return r.width / innerWidth; })()")
        check("Now playing fills most of the width", big > .8, str(big))
        pg.evaluate("(() => { const el = document.querySelector('.card.on'); el.classList.add('settled'); window.__stageFit && __stageFit(el); })()")
        pg.wait_for_timeout(2600)
        low = pg.evaluate("(() => { const r = document.querySelector('.card.on .fit').getBoundingClientRect(); return [r.top / innerHeight, r.bottom / innerHeight]; })()")
        check("settled card sits low and on screen", low[0] > .6 and low[1] <= 1.0, str(low))
        shot(pg, "9_now_playing_settled")
        pg.keyboard.press("PageUp"); pg.wait_for_timeout(300)
        check("Back returns to Up next", pg.evaluate("__stage.curKey()") == "stage0")
        pg.keyboard.press("b"); pg.wait_for_timeout(300)
        check("B (blank key) = scenery only", pg.evaluate("__stage.curKey()") is None and pg.evaluate("__stage.st.clear") is True)
        pg.keyboard.press("PageDown"); pg.wait_for_timeout(300)
        check("Next from scenery = next item", pg.evaluate("__stage.curKey()") == "piece0-0")
        pg.keyboard.press("F5"); pg.wait_for_timeout(800)
        check("F5 (clicker slideshow key) doesn't reload", pg.evaluate("__stage.curKey()") == "piece0-0" and pg.evaluate("!!window.__stage"))
        pg.reload(); pg.wait_for_timeout(1500)
        check("reload keeps the place", pg.evaluate("__stage.curKey()") == "piece0-0")
        pg.keyboard.press("a"); pg.wait_for_timeout(300)
        check("A = back to Auto (scenery)", pg.evaluate("__stage.st.mode") == "auto" and pg.evaluate("__stage.curKey()") is None)
        # Program list jump (touch)
        pg.mouse.click(960, 300); pg.wait_for_timeout(500)
        check("a tap shows the control bar", "awake" in pg.get_attribute("body", "class"))
        pg.click("#bWelcome"); pg.wait_for_timeout(300)
        check("Welcome button holds the title", pg.evaluate("__stage.curKey()") == "title" and pg.evaluate("__stage.st.mode") == "manual")
        pg.wait_for_timeout(1000)
        check("still the title a moment later (no loop)", pg.evaluate("__stage.curKey()") == "title")
        pg.keyboard.press("a"); pg.wait_for_timeout(300)
        pg.mouse.click(960, 300); pg.wait_for_timeout(500)
        shot(pg, "10_control_bar")
        pg.click("#bList"); pg.wait_for_timeout(300)
        shot(pg, "11_program_list")
        pg.click("#sheetList button:has-text('March of the Frost Giants')"); pg.wait_for_timeout(1800)
        check("Program list jumps to a piece", pg.evaluate("__stage.curKey()") == "piece4-1")
        shot(pg, "12_frost_giants")
        pg.keyboard.press("End"); pg.wait_for_timeout(1800)
        check("End = Thank you card", pg.evaluate("__stage.curKey()") == "thanks")
        shot(pg, "13_thanks")
        for sc, name in (("crystals", "14_scene_crystals"), ("flake", "15_scene_flake")):
            pg.keyboard.press("b"); pg.evaluate("__stage.cmd('scene','%s')" % sc); pg.wait_for_timeout(9000)
            shot(pg, name)
        check("snowflake scene shows the big flake", "on" in pg.get_attribute("#bigWrap", "class"))

        # ---------- phone remote ----------
        pg.evaluate("__stage.cmd('scene','rotate'); __stage.cmd('auto')")
        for _ in range(20):
            if pg.evaluate("__stage.net().state") == "on": break
            pg.wait_for_timeout(300)
        net = pg.evaluate("__stage.net()")
        check("board remote is listening (fake peer)", net["state"] == "on" and len(net["code"] or "") == 4, str(net))
        ph = c.new_page(); ph.set_viewport_size({"width": 400, "height": 860}); ph.on("pageerror", lambda e: errs.append(str(e)))
        ph.goto(base + "stage-remote.html?peerfake=1&c=" + net["code"] + "&k=" + net["key"]); ph.wait_for_timeout(1500)
        check("remote connects and shows the board state", "Connected" in ph.inner_text("#conn") and "Concert scenery" in ph.inner_text("#now"),
              ph.inner_text("#conn"))
        check("the right key gets the direct link (not just the relay)", pg.evaluate("__stage.net().conns") >= 1 and "web relay" not in ph.inner_text("#conn"),
              str(pg.evaluate("__stage.net()")) + " " + ph.inner_text("#conn"))
        ph.click("#next"); ph.wait_for_timeout(800)
        check("remote Next drives the board", pg.evaluate("__stage.st.mode") == "manual" and pg.evaluate("__stage.st.idx") >= 1)
        ph.click("#list button:has-text('Star-Taker')"); ph.wait_for_timeout(800)
        check("remote jump to Star-Taker", pg.evaluate("__stage.curKey()") == "piece3-1")
        check("remote shows what's on the board", "Star-Taker" in ph.inner_text("#now"), ph.inner_text("#now"))
        ph.screenshot(path=str(shots / "16_remote.png")) if shots else None
        ph.click("#welcome"); ph.wait_for_timeout(800)
        check("remote Welcome holds the title card", pg.evaluate("__stage.curKey()") == "title" and pg.evaluate("__stage.st.mode") == "manual"
              and "Holding" in ph.inner_text("#now"))
        ph.click("#auto"); ph.wait_for_timeout(600)
        check("remote Auto", pg.evaluate("__stage.st.mode") == "auto")
        # second route: web relay only (phone on cell data, school firewall blocks the direct link)
        ph2 = c.new_page(); ph2.set_viewport_size({"width": 400, "height": 860}); ph2.on("pageerror", lambda e: errs.append(str(e)))
        ph2.goto(base + "stage-remote.html?peerfake=1&nopeer=1&c=" + net["code"] + "&k=" + net["key"]); ph2.wait_for_timeout(1500)
        check("relay-only remote connects", "web relay" in ph2.inner_text("#conn") and "Concert scenery" in ph2.inner_text("#now"),
              ph2.inner_text("#conn"))
        ph2.click("#next"); ph2.wait_for_timeout(800)
        check("relay remote Next drives the board", pg.evaluate("__stage.st.mode") == "manual")
        ph2.click("#list button:has-text('Nevesxis')"); ph2.wait_for_timeout(800)
        check("relay remote jump + state comes back", pg.evaluate("__stage.curKey()") == "piece4-2" and "Nevesxis" in ph2.inner_text("#now"),
              ph2.inner_text("#now"))
        check("direct remote also sees the relay's change", "Nevesxis" in ph.inner_text("#now"), ph.inner_text("#now"))
        ph2.click("#auto"); ph2.wait_for_timeout(600)
        check("relay remote Auto (each command once)", pg.evaluate("__stage.st.mode") == "auto")
        # remote key (12/13/2026): the code alone, or a wrong key, can't see the program or drive the board
        check("board chip doesn't show the code+key", net["key"] not in pg.inner_text("#codeChip"), pg.inner_text("#codeChip"))
        before = pg.evaluate("__stage.st.idx"), pg.evaluate("__stage.st.mode")
        ph3 = c.new_page(); ph3.on("pageerror", lambda e: errs.append(str(e))); ph3.goto(base + "stage-remote.html?peerfake=1&c=" + net["code"]); ph3.wait_for_timeout(1500)
        check("code only: asks for the whole code, connects to nothing", "missing its key" in ph3.inner_text("#joinMsg") and "hide" not in ph3.get_attribute("#join", "class"),
              ph3.inner_text("#joinMsg"))
        ph4 = c.new_page(); ph4.on("pageerror", lambda e: errs.append(str(e))); ph4.goto(base + "stage-remote.html?peerfake=1&c=" + net["code"] + "&k=WRONG2"); ph4.wait_for_timeout(2500)
        check("wrong key (direct): refused, no program shown", "out of date" in ph4.inner_text("#conn") and "hide" in ph4.get_attribute("#app", "class"), ph4.inner_text("#conn"))
        ph4.evaluate("document.getElementById('next') && document.getElementById('next').click()"); ph4.wait_for_timeout(800)
        ph5 = c.new_page(); ph5.on("pageerror", lambda e: errs.append(str(e))); ph5.goto(base + "stage-remote.html?peerfake=1&nopeer=1&c=" + net["code"] + "&k=WRONG2"); ph5.wait_for_timeout(2500)
        check("wrong key (relay): never connects", "Connected" not in ph5.inner_text("#conn") and "hide" in ph5.get_attribute("#app", "class"), ph5.inner_text("#conn"))
        ph5.evaluate("document.getElementById('next').click()"); ph5.wait_for_timeout(800)
        check("wrong keys changed nothing on the board", (pg.evaluate("__stage.st.idx"), pg.evaluate("__stage.st.mode")) == before)
        ph6 = c.new_page(); ph6.on("pageerror", lambda e: errs.append(str(e))); ph6.goto(base + "stage-remote.html?peerfake=1"); ph6.fill("#code", net["code"] + "-" + net["key"]); ph6.click("#go"); ph6.wait_for_timeout(1800)
        check("typing the whole code connects", "Connected" in ph6.inner_text("#conn"), ph6.inner_text("#conn"))
        c.close()

        # ---------- every card fits (fullscreen 16:9, laptop, 16:10, 4:3, 4K) ----------
        FITS = """(() => { const card = document.querySelector('.card.on'); if (!card) return 'no card';
            const els = [card.querySelector('.fit')].concat(Array.from(card.querySelectorAll('.fit *')));
            for (const e of els) { const r = e.getBoundingClientRect(); if (!r.width) continue;
              if (r.left < -1 || r.top < -1 || r.right > innerWidth + 1 || r.bottom > innerHeight + 1)
                return (e.className || e.tagName) + ' ' + Math.round(r.left) + ',' + Math.round(r.right) + ' of ' + innerWidth; }
            return 'ok'; })()"""
        for size in ((1920, 1080), (1366, 768), (1280, 800), (1024, 768), (3840, 2160)):
            c = ctx_at("2026-12-09T17:20:00", size)
            pg = c.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base + "stage.html?noremote=1"); pg.wait_for_timeout(1500)
            pg.add_style_tag(content=".card { transition: none !important; }")
            bad = []
            for key in ("title", "prog0", "prog1", "prog2", "prog3", "etq", "guest"):
                pg.evaluate("__stage.preshowTo('%s')" % key); pg.wait_for_timeout(250)
                r = pg.evaluate(FITS)
                if r != "ok": bad.append(key + ": " + r)
            for i in range(len(pg.evaluate("__stage.items"))):
                pg.evaluate("__stage.cmd('go', %d)" % i); pg.wait_for_timeout(150)
                r = pg.evaluate(FITS)
                if r != "ok": bad.append(str(i) + ": " + r)
            check(f"every card fits at {size[0]}x{size[1]}", not bad, "; ".join(bad[:3]))
            if size == (1920, 1080):
                pg.evaluate("__stage.cmd('auto')"); pg.evaluate("__stage.preshowTo('title')"); pg.wait_for_timeout(400)
                shot(pg, "17_title_1080")
            if size == (1024, 768):
                pg.evaluate("__stage.cmd('auto')"); pg.evaluate("__stage.preshowTo('title')"); pg.wait_for_timeout(400)
                shot(pg, "18_title_4x3")
            c.close()

        check("no page errors", not errs, "; ".join(errs[:3]))
        browser.close()
    httpd.shutdown()
    print(f"\n{sum(results)}/{len(results)} passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
