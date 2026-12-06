"""
Cyberebels "Threat Radar" post renderer.

    python threat-radar/render.py threat-radar/data/2026-12-06.json cyberebels-social/ThreatRadar-2026-12-06.jpg

data.json:
{
  "date_line": "// WEEK OF DEC 1–6, 2026",
  "items": [                       // 3 or 4 items
    {"product": "JetBrains TeamCity", "tag": "IN THE WILD",
     "cve": "CVE-2026-136858", "what": "One short plain-English sentence."}
  ]
}
tag: "CISA KEV", "IN THE WILD" or "PoC PUBLIC".
Exits with an error (no image) if the text does not fit the 1080x1350 frame,
so the caller can shorten it and try again.
"""
import html
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:'JetBrains Mono';src:url('%(jbm)s');font-weight:100 900}
@font-face{font-family:'Space Grotesk';src:url('%(sg)s');font-weight:300 700}
body{margin:0}
.grid-bg{background-image:linear-gradient(rgba(57,255,136,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(57,255,136,.06) 1px,transparent 1px);background-size:54px 54px}
.mono{font-family:'JetBrains Mono',monospace}
</style></head><body>
<div id="root" class="grid-bg" style="width:1080px;height:1350px;box-sizing:border-box;padding:72px 76px;background-color:#05090a;color:#e8fff2;font-family:'Space Grotesk',sans-serif;display:flex;flex-direction:column;gap:30px;overflow:hidden">
<div class="mono" style="display:flex;align-items:center;justify-content:space-between;font-size:26px;font-weight:700;letter-spacing:.12em">
<span style="color:#39ff88">CYBEREBELS</span>
<span style="display:flex;align-items:center;gap:12px;color:#ffb44d"><span style="width:14px;height:14px;border-radius:50%%;background:#ffb44d"></span>THREAT RADAR</span>
</div>
<div style="display:flex;flex-direction:column;gap:10px">
<span class="mono" style="font-size:26px;color:#9fbfae">%(date_line)s</span>
<h1 style="margin:0;font-size:76px;line-height:1;font-weight:700;letter-spacing:-.02em">Exploited <span style="color:#ffb44d">this week</span></h1>
</div>
<div id="items" style="flex:none;display:flex;flex-direction:column;gap:14px">%(items)s</div>
<div style="margin-top:auto;display:flex;align-items:center;justify-content:space-between;gap:20px">
<span style="font-size:30px;font-weight:700">Run any of these? Patch now.</span>
<span class="mono" style="font-size:32px;font-weight:800;color:#39ff88">cyberebels.com</span>
</div>
</div></body></html>"""

ITEM = """<div style="border:2px solid #1d3a2c;border-radius:18px;background:#08110d;padding:20px 26px;display:flex;flex-direction:column;gap:8px">
<div style="display:flex;justify-content:space-between;align-items:center;gap:16px">
<span style="font-size:32px;font-weight:700;line-height:1.15">%(product)s</span>
<span class="mono" style="flex:none;font-size:18px;font-weight:700;color:#1a0f00;background:#ffb44d;border-radius:8px;padding:6px 12px">%(tag)s</span>
</div>
<span class="mono" style="font-size:21px;color:#39ff88">%(cve)s</span>
<span style="font-size:23px;line-height:1.35;color:#a8c4b6">%(what)s</span>
</div>"""


def main(data_path, out_path):
    data = json.loads(Path(data_path).read_text(encoding="utf-8"))
    items = data["items"]
    if not 3 <= len(items) <= 4:
        sys.exit("need 3 or 4 items")
    e = lambda s: html.escape(str(s))
    page = PAGE % {
        "jbm": (FONTS / "JetBrainsMono.ttf").as_uri(),
        "sg": (FONTS / "SpaceGrotesk.ttf").as_uri(),
        "date_line": e(data["date_line"]),
        "items": "".join(ITEM % {k: e(it[k]) for k in ("product", "tag", "cve", "what")} for it in items),
    }
    tmp = Path(out_path).with_suffix(".tmp.html")
    tmp.write_text(page, encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        p = b.new_page(viewport={"width": 1080, "height": 1350})
        p.goto(tmp.as_uri())
        p.evaluate("document.fonts.ready")
        p.wait_for_timeout(300)
        fonts_ok = p.evaluate("document.fonts.check(\"700 20px 'Space Grotesk'\") && document.fonts.check(\"700 20px 'JetBrains Mono'\")")
        # content must end above the footer row
        fits = p.evaluate("""(() => { const it = document.getElementById('items').getBoundingClientRect();
            const foot = document.querySelector('#root > div:last-child').getBoundingClientRect();
            return it.bottom + 24 <= foot.top && foot.bottom <= 1350 - 60; })()""")
        png = Path(out_path).with_suffix(".png")
        p.screenshot(path=str(png))
        b.close()
    tmp.unlink()
    if not fonts_ok:
        png.unlink(); sys.exit("fonts failed to load")
    if not fits:
        png.unlink(); sys.exit("TEXT TOO LONG: shorten the 'what' lines or use 3 items, then rerun")
    from PIL import Image
    Image.open(png).convert("RGB").save(out_path, quality=92, optimize=True)
    png.unlink()
    print("wrote", out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
