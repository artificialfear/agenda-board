"""Build stage.html (concert display) from tools/stage/stage.src.html.

Inlines the Jost fonts, the poster snowflake and ptnet.js so the built page needs no network once it has loaded
(the phone remote still loads lib/peerjs.min.js when it can). Run from anywhere:
    python3 tools/stage/build_stage.py
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "tools" / "stage" / "stage.src.html"
OUT = ROOT / "stage.html"


def b64(p):
    return base64.b64encode((ROOT / p).read_bytes()).decode()


def main():
    s = SRC.read_text(encoding="utf-8")
    fonts = "".join(
        '@font-face { font-family: "Jost"; font-weight: %d; font-style: normal; font-display: block; '
        'src: url(data:font/woff2;base64,%s) format("woff2"); }\n' % (w, b64("assets/jost-latin-%d-normal.woff2" % w))
        for w in (300, 400, 500, 600))
    for marker, value in (
        ("/*INLINE-FONTS*/", fonts),
        ("/*INLINE-FLAKE*/", "data:image/webp;base64," + b64("assets/winterlude-flake.webp")),
        ("/*INLINE-PTNET*/", (ROOT / "ptnet.js").read_text(encoding="utf-8")),
        ("/*INLINE-RELAY*/", (ROOT / "stagerelay.js").read_text(encoding="utf-8")),
        ("/*INLINE-QR*/", (ROOT / "lib" / "qrcode.js").read_text(encoding="utf-8")),
    ):
        assert s.count(marker) == 1, marker
        s = s.replace(marker, value)
    OUT.write_text(s, encoding="utf-8")
    print("wrote", OUT.relative_to(ROOT), "%.0f KB" % (OUT.stat().st_size / 1024))


if __name__ == "__main__":
    main()
