"""2.41.0: Concert Day screen (concert.js).

Stubs the Board Settings (a=config) with a concert today and checks: shows over each class's agenda slide on the concert
date (MAP day 12/9), the class's own band is highlighted, 📋 Agenda flips back + a new class brings it back, not on the
welcome screen, not on other days, "Concert screen" Off, slide jobs card hidden under it.
Run:  python3 tests/concert_smoke.py [--shots DIR]
"""
import http.server, json, socketserver, sys, threading
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PORT = 8779
INIT = "localStorage.setItem('agendaBoard.settings', JSON.stringify({closingUrl: 'https://script.google.com/macros/s/X/exec?k=KEY'})); window.__agendaKeepAwake = true;"
CFG = {
    "Concert dates": "12/9 Winterlude: Winter Band Concert",
    "Concert times": "6th Grade Bands | 5:30 PM | 6:00 PM; 7th Grade Band | 6:15 PM | 6:30 PM; 8th Grade Band | 6:45 PM | 7:00 PM",
    "Concert place": "STEM Gym · enter through J Hall (by the gym)",
    "Concert attire": "STEM Band polo · black slacks or skirt · black belt · black shoes (closed toe) · black socks · festive headwear optional",
    "Concert bring": "Instrument, accessories (reeds, oil, sticks/mallets) and your music",
    "Concert screen": "On",
}



# 2.42.0: these buttons live in the More panel now. avail() = the tool is offered today (shown in the panel);
# more_click() opens More, then taps it, like Mat would.
def avail(pg, sel):
    return pg.evaluate("(s => { const e = document.querySelector(s); return !!e && getComputedStyle(e).display !== 'none'; })", sel)


def more_click(pg, sel):
    if not pg.evaluate("document.getElementById('moreSheet').classList.contains('open')"):
        pg.click("#btnMore")
    pg.click(sel)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass


results = []
def check(label, ok, detail=""):
    results.append(ok)
    print(("PASS" if ok else "FAIL"), f"{label:48s}" + ("" if ok else f" {detail}"))


def main():
    shots = None
    if "--shots" in sys.argv:
        shots = Path(sys.argv[sys.argv.index("--shots") + 1]); shots.mkdir(parents=True, exist_ok=True)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), Quiet)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chromium")

        def board(t, cfg, size=(1920, 1080)):
            ctx = browser.new_context(viewport={"width": size[0], "height": size[1]}, timezone_id="America/New_York")
            ctx.add_init_script(INIT)
            ctx.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<body style='background:#fff'>slide</body>"))
            def script(route):
                q = {k: v[0] for k, v in parse_qs(urlparse(route.request.url).query, keep_blank_values=True).items()}
                body = {"ok": True, "config": dict(cfg)} if q.get("a") == "config" else {"ok": False, "error": "no"}
                route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(body))
            ctx.route("https://script.google.com/**", script)
            pg = ctx.new_page(); pg.clock.install(time=t)
            pg.goto(f"http://127.0.0.1:{PORT}/index.html"); pg.wait_for_timeout(300)
            pg.clock.fast_forward("00:03"); pg.wait_for_timeout(400)
            pg.clock.fast_forward("00:06"); pg.wait_for_timeout(300)
            return ctx, pg

        st = lambda pg: pg.evaluate("window.__concert.state()")
        vis = lambda pg, sel: pg.evaluate(f"(() => {{ const e = document.querySelector('{sel}'); return !!e && getComputedStyle(e).display !== 'none'; }})()")

        # 12/9 MAP day: 3rd Block 9:30–10:15 (slide from 9:27)
        ctx, pg = board("2026-12-09T09:35:00", CFG)
        s = st(pg)
        check("3rd Block: Concert Day screen open", s["open"] and vis(pg, "#concert"), s)
        check("3rd Block: 7th Grade Band highlighted", "7th Grade Band" in s["mine"], s["mine"])
        check("shows times, place, attire, bring, rule", all(x in s["text"] for x in ["6:15 PM", "6:45 PM", "J Hall", "black belt", "sticks/mallets",
              "three of my peers", "what if", "ONLY after this"]), s["text"][:200])
        check("title from Concert dates row", "Winterlude: Winter Band Concert" in s["text"])
        check("button says Agenda", "Agenda" in s["btn"] and vis(pg, "#btnConcert"), s["btn"])
        if shots: pg.screenshot(path=str(shots / "concert_3rd.png"))
        more_click(pg, "#btnConcert"); pg.wait_for_timeout(200); s = st(pg)
        check("📋 Agenda flips to the slide", not s["open"] and "Concert" in s["btn"] and vis(pg, "#btnConcert"), s)
        if shots: pg.screenshot(path=str(shots / "concert_flipped.png"))
        more_click(pg, "#btnConcert"); pg.wait_for_timeout(200)
        check("🎺 Concert brings it back", st(pg)["open"])
        more_click(pg, "#btnConcert"); pg.wait_for_timeout(200)
        pg.clock.fast_forward("40:00"); pg.wait_for_timeout(600)       # 10:15+ → 4th Block
        s = st(pg)
        check("next class starts on the Concert Day screen", s["open"] and pg.evaluate("window.__agendaBoard.shown()") == "4th", s)
        check("slide jobs card hidden under it", not vis(pg, "#slideJobs"))
        ctx.close()

        # 1st Block 12:05 (8th grade), 7th Block (6th grade)
        for t, want, name in [("2026-12-09T12:10:00", "8th Grade Band", "1st"), ("2026-12-09T14:00:00", "6th Grade Bands", "7th")]:
            ctx, pg = board(t, CFG); s = st(pg)
            check(f"{name} Block highlights {want}", s["open"] and want in s["mine"], s["mine"])
            if shots: pg.screenshot(path=str(shots / f"concert_{name}.png"))
            ctx.close()

        # welcome screen (between classes) → no Concert Day screen, banner instead
        ctx, pg = board("2026-12-09T11:30:00", CFG); s = st(pg)
        check("welcome screen: no Concert Day screen", not s["open"] and not vis(pg, "#btnConcert"), s)
        check("welcome banner shows the concert", "Winterlude" in pg.inner_text("#wxBanner"))
        ctx.close()

        # another day → nothing
        ctx, pg = board("2026-12-10T09:35:00", CFG); s = st(pg)
        check("not on other days", not s["open"] and not s["can"], s); ctx.close()

        # Concert screen Off
        off = dict(CFG); off["Concert screen"] = "Off"
        ctx, pg = board("2026-12-09T09:35:00", off); s = st(pg)
        check("Concert screen Off = none", not s["open"] and not s["can"], s); ctx.close()

        # row removed later → settings cleared
        cfg2 = dict(CFG); del cfg2["Concert place"]
        ctx, pg = board("2026-12-09T09:35:00", cfg2); s = st(pg)
        check("blank row left out", s["open"] and "J Hall" not in s["text"], s["text"][:120]); ctx.close()

        # small screen (laptop) still fits
        ctx, pg = board("2026-12-09T09:35:00", CFG, (1366, 768))
        ov = pg.evaluate("(() => { const c = document.getElementById('concert'); return [...c.querySelectorAll('.c-card')].some(e => e.scrollHeight > e.clientHeight + 2); })()")
        check("1366x768: cards don't overflow", not ov)
        if shots: pg.screenshot(path=str(shots / "concert_1366.png"))
        ctx.close()
        browser.close()
    httpd.shutdown()
    print(f"\n{sum(results)}/{len(results)} passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
