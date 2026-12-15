"""What the board does when something fails: the outside PeerJS service drops while devices are connected, the browser can't save,
Google doesn't answer. Uses the REAL PeerJS library against a local server. Made-up students only.
Needs `npm i peer@1 express@4`; PEER_NODE_MODULES = that node_modules folder.  Run: python3 tests/outage_smoke.py"""
import http.server, json, os, socket, socketserver, subprocess, sys, threading, time
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent; NM = os.environ.get("PEER_NODE_MODULES", str(ROOT.parent / "peerserver" / "node_modules")); RES = []
def check(n, ok, x=""):
    RES.append(bool(ok)); print("PASS" if ok else "FAIL", n, "" if ok else str(x)[:500], flush=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass
SERVER = 'const e=require("express"),h=require("http"),{ExpressPeerServer:P}=require("peer");const a=e(),s=h.createServer(a);a.use("/",P(s,{path:"/"}));s.listen(9000,"127.0.0.1")'
def service():
    p = subprocess.Popen(["node", "-e", SERVER], env=dict(os.environ, NODE_PATH=NM), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(100):
        try: socket.create_connection(("127.0.0.1", 9000), 0.2).close(); return p
        except OSError: time.sleep(0.1)
    sys.exit("local PeerJS server didn't start")
LOCAL = ';(function(){var P=window.Peer;window.Peer=function(i,o){if(typeof i==="object"){o=i;i=undefined}o=Object.assign({},o,{host:"127.0.0.1",port:9000,path:"/",secure:false,config:{iceServers:[]}});return i?new P(i,o):new P(o)}})();'
STU = [{"id": "a1", "n": "Ana R."}, {"id": "b2", "n": "Ben K."}, {"id": "c3", "n": "Cy L."}]
fail = set(); hang = set(); saved = []; sets = []
def main():
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Quiet); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{srv.server_address[1]}/"
    def script(r):
        q = {k: v[0] for k, v in parse_qs(urlparse(r.request.url).query, keep_blank_values=True).items()}; a = q.get("a")
        if a in fail: return r.abort()
        if a in hang: return None
        grid = {"ok": True, "block": q.get("block"), "days": ["MON", "TUE", "WED", "THU", "FRI"], "rows": ["Effort"], "values": [["3", "3", "3", "3", "3"]]}
        b = {"ok": True, "config": {"Playing Test PIN": "2468"}, "songs": [], "blocks": []}
        if a == "ptest": b = {"ok": True, "block": q["block"], "test": "Scale 1", "students": STU, "scores": {}}
        if a == "ptscore": saved.append(q); b = {"ok": True, "saved": {"id": q["id"], "s": q["s"]}}
        if a == "get": b = grid
        if a == "set": sets.append(q); b = grid
        r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(b))
    ps = service()
    try:
      with sync_playwright() as p:
        br = p.chromium.launch(channel="chromium", args=["--autoplay-policy=no-user-gesture-required"])
        def ctx(board=False, extra=""):
            c = br.new_context(viewport={"width": 1920, "height": 1080} if board else {"width": 820, "height": 1100}, timezone_id="America/New_York")
            if board: c.add_init_script("localStorage.setItem('agendaBoard.settings', JSON.stringify({closingUrl:'https://script.google.com/macros/s/X/exec?k=KEY'}));" + extra)
            c.route("https://script.google.com/**", script); c.route("https://docs.google.com/**", lambda r: r.fulfill(status=200, content_type="text/html", body="<p>stub</p>"))
            c.route("**/lib/peerjs.min.js*", lambda r: r.fulfill(status=200, content_type="text/javascript", body=(ROOT / "lib/peerjs.min.js").read_text(encoding="utf-8") + LOCAL)); return c
        # ---- Rhythm Tap with three student iPads, names failing to load at first
        fail.add("ptest"); b = ctx(True).new_page(); b.goto(U + "index.html?test=2026-11-13T08:10:00&speed=1"); b.wait_for_timeout(600); b.click("#btnRhythm"); b.wait_for_timeout(700); b.click("#mTap")
        b.wait_for_function("window.__rtap.state().status==='ready'", timeout=15000); fail.clear()
        try: b.wait_for_function("window.__rtap.state().roster===3", timeout=15000); check("Rhythm Tap: the name list loads by itself after a failed try", True)
        except Exception: check("Rhythm Tap: the name list loads by itself after a failed try", False); b.evaluate("document.querySelector('#mTap').click()"); b.wait_for_timeout(300); b.evaluate("document.querySelector('#mTap').click()"); b.wait_for_timeout(1500)
        code = b.evaluate("window.__rtap.state().code"); kids = []
        for s in STU:
            k = ctx().new_page(); k.goto(U + "tap.html?c=" + code); k.wait_for_selector("#names button", timeout=20000); k.click(f"#names button:has-text('{s['n']}')"); k.wait_for_function("window.__tap.state().phase==='ready'"); kids.append(k)
        for k in kids: k.evaluate("window.__lost=0; new MutationObserver(()=>{ if(!/\\bok\\b/.test(document.getElementById('conn').className)) window.__lost++; }).observe(document.getElementById('conn'),{attributes:true})")
        b.wait_for_timeout(500); n0 = b.inner_text("#rtCard"); ps.kill(); ps.wait(); b.wait_for_timeout(12000)
        check("Rhythm Tap: all three iPads stay connected through a 12 s outage", "3 students ready" in n0 and "3 students ready" in b.inner_text("#rtCard") and all(k.evaluate("window.__lost") == 0 for k in kids), (n0[-120:], b.inner_text("#rtCard")[-160:], [k.evaluate("window.__lost") for k in kids]))
        ps = service(); k = ctx().new_page(); k.goto(U + "tap.html?c=" + code)
        try: k.wait_for_selector("#names button", timeout=40000); check("Rhythm Tap: new iPads can join once it's back", True)
        except Exception: check("Rhythm Tap: new iPads can join once it's back", False)
        for x in kids + [k]: x.context.close()
        b.context.close()
        # ---- Playing Test: phone remote through an outage, then scores when the browser can't save
        b = ctx(True).new_page(); b.clock.install(time="2026-11-12T09:40:00"); b.goto(U + "index.html"); b.wait_for_function("document.getElementById('pt').classList.contains('open')", timeout=15000)
        for _ in range(10): b.clock.run_for(500); b.wait_for_timeout(50)
        b.evaluate("document.getElementById('ptRemote').click()"); b.wait_for_timeout(1500); url = b.inner_text("#ptUrl"); r = ctx().new_page(); r.goto(url); r.evaluate("localStorage.setItem('ptRemote.pin','2468')"); r.reload()
        try:
            r.wait_for_function("document.getElementById('conn').className.indexOf('ok')>=0", timeout=20000); r.wait_for_timeout(800)
            r.evaluate("window.__lost=0; new MutationObserver(()=>{ if(!/\\bok\\b/.test(document.getElementById('conn').className)) window.__lost++; }).observe(document.getElementById('conn'),{attributes:true})")
            ps.kill(); ps.wait()
            for _ in range(24): b.wait_for_timeout(500)
            check("Playing Test: the phone remote stays connected through an outage", r.evaluate("window.__lost") == 0 and b.evaluate("window.__ptest.conns()") == 1, (r.evaluate("window.__lost"), b.evaluate("window.__ptest.conns()"))); ps = service()
        except Exception as e: check("Playing Test: the phone remote stays connected through an outage", False, e)
        b.evaluate("()=>{ Storage.prototype.setItem=function(){throw new DOMException('full','QuotaExceededError')}; }"); b.evaluate("window.__ptest.act('score',{id:'b2',s:4,note:''})")
        for _ in range(8): b.clock.run_for(500); b.wait_for_timeout(100)
        check("Playing Test: a score still reaches the sheet when the board can't save", any(q["id"] == "b2" and q["s"] == "4" for q in saved), saved); b.context.close()
        # ---- closing scores: a failed save tries again by itself; a save Google never answers doesn't block the rest
        b = ctx(True, "localStorage.setItem('agendaBoard.ptOn', JSON.stringify({date:'2026-11-12',on:false}));").new_page(); b.clock.install(time="2026-11-12T09:40:00"); b.goto(U + "index.html")
        for _ in range(8): b.clock.run_for(500); b.wait_for_timeout(60)
        b.evaluate("document.getElementById('btnScores').click()")
        for _ in range(8): b.clock.run_for(300); b.wait_for_timeout(60)
        TAP = "(v)=>document.querySelector('#sGrid button[data-r][data-v=\"'+v+'\"]').click()"
        fail.add("set"); b.evaluate(TAP, "2"); b.wait_for_timeout(300); b.clock.run_for(300); msg = b.inner_text("#sMsg"); fail.clear(); n = len(sets); b.clock.run_for(21000); b.wait_for_timeout(400)
        check("Closing scores: a failed save says so and then retries by itself", "Not saved" in msg and len(sets) == n + 1 and sets[-1]["v"] == "2", (msg, sets))
        hang.add("set"); b.evaluate(TAP, "1"); b.wait_for_timeout(300); b.clock.run_for(46000); b.wait_for_timeout(200); msg = b.inner_text("#sMsg"); hang.clear(); b.clock.run_for(21000); b.wait_for_timeout(400)
        check("Closing scores: a save that never gets an answer is given up and retried", "Not saved" in msg and sets[-1]["v"] == "1", (msg, sets[-2:])); b.context.close()
    finally: ps.kill(); srv.shutdown()
    print("%d/%d passed" % (sum(RES), len(RES))); sys.exit(0 if all(RES) else 1)
main()
