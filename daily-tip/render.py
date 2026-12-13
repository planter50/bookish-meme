"""
Cyberebels daily tip card renderer (Pillow only, no browser needed).

    python3 daily-tip/render.py daily-tip/data/<date>.json cyberebels-social/Tip-<date>.jpg

data.json:
{
  "kicker": "SCAM ALERT",                  // short label, top right
  "headline": "That delivery text is bait.",
  "highlight": "bait.",                    // words at the END of the headline shown in orange
  "points": ["...", "...", "..."],         // 2 or 3 short sentences
  "cta": "Check a link free"               // bottom left, an arrow is added
}
Exits with an error (no image) if the text does not fit the 1080x1350 frame,
so the caller can shorten it and try again.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "threat-radar" / "fonts"
if not (FONTS / "SpaceGrotesk.ttf").exists():
    FONTS = HERE

W, H = 1080, 1350
PAD_X, PAD_TOP, PAD_BOTTOM = 84, 84, 84
BG = (5, 9, 10)
GRID = (14, 30, 22)
TEXT = (232, 255, 242)
MUTED = (159, 191, 174)
BODY = (198, 222, 209)
GREEN = (57, 255, 136)
ORANGE = (255, 180, 77)
BOX_BG = (8, 17, 13)
BOX_LINE = (29, 58, 44)


def font(name, size, weight):
    f = ImageFont.truetype(str(FONTS / name), size)
    f.set_variation_by_name(weight)
    return f


def spaced(draw, xy, text, f, fill, spacing):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + spacing
    return x


def spaced_width(draw, text, f, spacing):
    return sum(draw.textlength(ch, font=f) + spacing for ch in text) - spacing


def wrap(draw, words, f, width):
    lines, cur = [], []
    for w in words:
        trial = " ".join([c[0] for c in cur] + [w[0]])
        if cur and draw.textlength(trial, font=f) > width:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines


def main(data_path, out_path):
    d = json.loads(Path(data_path).read_text(encoding="utf-8"))
    points = d["points"]
    if not 2 <= len(points) <= 3:
        sys.exit("need 2 or 3 points")
    headline, hi = d["headline"].strip(), d.get("highlight", "").strip()
    if hi and not headline.endswith(hi):
        sys.exit("highlight must be the last words of the headline")

    img = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(img)
    for x in range(0, W, 54):
        dr.line([(x, 0), (x, H)], fill=GRID, width=1)
    for y in range(0, H, 54):
        dr.line([(0, y), (W, y)], fill=GRID, width=1)

    # top row
    mono_top = font("JetBrainsMono.ttf", 26, "Bold")
    spaced(dr, (PAD_X, PAD_TOP), "CYBEREBELS", mono_top, GREEN, 5)
    kicker = d["kicker"].upper()
    kw = spaced_width(dr, kicker, mono_top, 5)
    spaced(dr, (W - PAD_X - kw, PAD_TOP), kicker, mono_top, MUTED, 5)

    # headline: list of (word, colour)
    hi_words = hi.split() if hi else []
    all_words = headline.split()
    n_plain = len(all_words) - len(hi_words)
    words = [(w, TEXT) for w in all_words[:n_plain]] + [(w, ORANGE) for w in all_words[n_plain:]]
    width = W - 2 * PAD_X
    for size in (92, 84, 76, 68):
        hf = font("SpaceGrotesk.ttf", size, "Bold")
        lines = wrap(dr, words, hf, width)
        if len(lines) <= 3:
            break
    else:
        sys.exit("TEXT TOO LONG: shorten the headline")
    y = PAD_TOP + 110
    line_h = int(size * 1.06)
    space = dr.textlength(" ", font=hf)
    for line in lines:
        x = PAD_X
        for w, col in line:
            dr.text((x, y), w, font=hf, fill=col)
            x += dr.textlength(w, font=hf) + space
        y += line_h
    y += 46

    # point boxes
    num_f = font("JetBrainsMono.ttf", 26, "Bold")
    pf = font("SpaceGrotesk.ttf", 34, "Medium")
    text_x = PAD_X + 34 + 70
    text_w = W - PAD_X - 30 - text_x
    for i, p in enumerate(points, 1):
        plines = wrap(dr, [(w, BODY) for w in p.split()], pf, text_w)
        box_h = 34 * 2 + len(plines) * 46 - 6
        dr.rounded_rectangle([PAD_X, y, W - PAD_X, y + box_h], radius=18, fill=BOX_BG, outline=BOX_LINE, width=2)
        dr.text((PAD_X + 34, y + 36), f"{i:02d}", font=num_f, fill=GREEN)
        ty = y + 32
        for pl in plines:
            dr.text((text_x, ty), " ".join(w for w, _ in pl), font=pf, fill=BODY)
            ty += 46
        y += box_h + 18

    # footer
    cta_f = font("SpaceGrotesk.ttf", 32, "Bold")
    site_f = font("JetBrainsMono.ttf", 38, "ExtraBold")
    foot_y = H - PAD_BOTTOM - 44
    if y + 24 > foot_y:
        sys.exit("TEXT TOO LONG: shorten the points or use 2, then rerun")
    dr.text((PAD_X, foot_y + 4), d["cta"].rstrip(" →") + " →", font=cta_f, fill=TEXT)
    sw = dr.textlength("cyberebels.com", font=site_f)
    dr.text((W - PAD_X - sw, foot_y), "cyberebels.com", font=site_f, fill=GREEN)

    img.save(out_path, quality=92, optimize=True)
    print("wrote", out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
