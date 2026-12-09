"""2.42.0: bottom-left bar = Timer · Rhythm · More; the other tools in the More panel (Mat 12/9: "too jumbled", and the
closing scores pop-up covered the buttons). Checks: bar contents, panel groups (empty ones hidden), a tool closes the
panel, outside tap closes it, the bar stays tappable over the closing scores pop-up, More hides when nothing is in it.
Run:  python3 tests/more_smoke.py [--shots DIR]
"""
import http.server, json, socketserver, sys, threading
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PORT = 8783
INIT = "localStorage.setItem('agendaBoard.settings', JSON.stringify({closingUrl: 'https://script.google.com/macros/s/X/exec?k=KEY'})); window.__agendaKeepAwake = true;"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass


results = []
def check(label, ok, detail=""):
    results.append(ok)
    print(("PASS" if ok else "FAIL"), f"{label:52s}" + ("" if ok else f" {detail}"))


def main():
    shots = None
    if "--shots" in sys.argv:
        shots = Path(sys.argv[sys.argv.index("--shots") + 1]); shots.mkdir(parents=True, exist_ok=True)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), Quiet)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chromium")

        def board(t):
            ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, timezone_id="America/New_York")
            ctx.add_init_script(INIT)
            ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<body style='background:#eee'>slide</body>"))
            def script(route):
                q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
                body = {"ok": True, "config": {}} if q.get("a") == "config" else {"ok": False, "error": "no"}
                route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(body))
            ctx.route("https://script.google.com/**", script)
            pg = ctx.new_page(); pg.clock.install(time=t)
            pg.goto(f"http://127.0.0.1:{PORT}/index.html"); pg.wait_for_timeout(300)
            pg.clock.fast_forward("00:03"); pg.wait_for_timeout(400); pg.clock.fast_forward("00:06"); pg.wait_for_timeout(300)
            pg.mouse.click(960, 540); pg.wait_for_timeout(300)
            return ctx, pg

        bar = lambda pg: pg.evaluate("Array.from(document.querySelectorAll('#leftBar > button')).filter(e => getComputedStyle(e).display !== 'none').map(e => e.id)")
        groups = lambda pg: pg.evaluate("Array.from(document.querySelectorAll('#moreSheet .mg')).filter(g => !g.classList.contains('empty')).map(g => g.querySelector('.mg-h').textContent)")
        is_open = lambda pg: pg.evaluate("document.getElementById('moreSheet').classList.contains('open')")
        on_top = lambda pg, sel: pg.evaluate("""(s => { const e = document.querySelector(s), r = e.getBoundingClientRect();
            const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!hit && (hit === e || e.contains(hit)); })""", sel)

        ctx, pg = board("2026-12-11T09:40:00")        # a regular class (3rd Block)
        check("bar = Timer, Rhythm, More", bar(pg) == ["btnTimer", "btnRhythm", "btnMore"], bar(pg))
        pg.click("#btnMore"); pg.wait_for_timeout(200)
        check("More opens the panel", is_open(pg) and pg.inner_text("#btnMore").startswith("Close"))
        g = groups(pg)
        check("groups with tools show (Class, Music)", g == ["Class", "Music"], g)
        check("Club group hidden off the Club slide", "Club" not in g)
        check("panel sits above the bar", pg.evaluate("document.getElementById('moreSheet').getBoundingClientRect().bottom <= document.getElementById('leftBar').getBoundingClientRect().top"))
        if shots: pg.screenshot(path=str(shots / "more_open.png"))
        pg.mouse.click(1200, 400); pg.wait_for_timeout(200)
        check("tap outside closes it", not is_open(pg))
        pg.click("#btnMore"); pg.click("#btnScores"); pg.wait_for_timeout(400)
        check("a tool (Closing) opens and the panel closes", not is_open(pg) and pg.evaluate("document.getElementById('scores').classList.contains('open')"))
        check("Timer still tappable over the closing scores", on_top(pg, "#btnTimer"))
        check("More still tappable over the closing scores", on_top(pg, "#btnMore"))
        if shots: pg.screenshot(path=str(shots / "more_over_scores.png"))
        pg.click("#btnMore"); pg.wait_for_timeout(200)
        check("More opens over the closing scores", is_open(pg) and on_top(pg, "#btnMap"))
        pg.keyboard.press("Escape"); pg.wait_for_timeout(100)
        check("Escape closes it", not is_open(pg))
        pg.click("#btnTimer"); pg.wait_for_timeout(300)
        check("Timer opens from the bar", pg.is_visible("#timer"))
        check("More still offered while the timer is open", "btnMore" in bar(pg))
        pg.click("#btnMore"); pg.wait_for_timeout(200)
        check("Closing is in the panel during warm-ups too", pg.is_visible("#btnScores"))
        if shots: pg.screenshot(path=str(shots / "more_with_timer.png"))
        ctx.close()

        ctx, pg = board("2026-12-11T11:30:00")        # welcome screen between classes
        b = bar(pg)
        check("welcome: Rhythm hidden, More only if it has tools", "btnRhythm" not in b and ("btnMore" in b) == bool(groups(pg) or pg.evaluate("window.__more.sync()")), b)
        pg.evaluate("document.body.classList.remove('can-score','can-rhythm','has-book','has-jobs','has-seats','has-concert'); document.getElementById('btnMap').style.display='none'")
        pg.evaluate("window.__more.sync()"); pg.wait_for_timeout(100)
        check("More hides when the panel would be empty", "btnMore" not in bar(pg), bar(pg))
        ctx.close()
        browser.close()
    httpd.shutdown()
    print(f"\n{sum(results)}/{len(results)} passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
