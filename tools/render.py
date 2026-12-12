#!/usr/bin/env python3
"""FYNX headline card renderer (1080x1350, Instagram 4:5), black & white.

Usage: python3 render.py spec.json out.png
spec = {
  "tag": "JUST IN",                       # small label above headline
  "headline": "US home sales *plunge 6.2%* in November",  # *word* = highlighted
  "stat": "-6.2%",                        # big number in visual area
  "stat_label": "EXISTING HOME SALES, NOV",
  "series": [3.9, 3.8, ...],              # optional real data points for the chart
  "series_labels": ["JUN", ..., "NOV"],   # optional
  "trend": "down",                        # up | down (used when no series)
  "source": "Source: NAR via Benzinga"
}
"""
import json, sys, math
from PIL import Image, ImageDraw, ImageFont

HERE = __file__.rsplit("/", 1)[0] or "."
W, H = 1080, 1350
WHITE, BLACK, GREY, DIM = (255, 255, 255), (0, 0, 0), (150, 150, 150), (38, 38, 38)
ANTON = f"{HERE}/fonts/Anton-Regular.ttf"
OSWALD = f"{HERE}/fonts/Oswald-VF.ttf"


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def tokens(headline):
    out, hi = [], False
    for part in headline.replace("*", "\x00*\x00").split("\x00"):
        if part == "*":
            hi = not hi
        elif part:
            out += [(w, hi) for w in part.upper().split()]
    return out


def layout(words, f, maxw, gap):
    lines, cur, curw = [], [], 0
    for w, hi in words:
        ww = f.getlength(w)
        if cur and curw + gap + ww > maxw:
            lines.append(cur); cur, curw = [], 0
        cur.append((w, hi, ww)); curw += (gap if len(cur) > 1 else 0) + ww
    if cur:
        lines.append(cur)
    return lines


def draw_chart(d, box, spec):
    x0, y0, x1, y1 = box
    for i in range(5):  # grid
        y = y0 + i * (y1 - y0) / 4
        d.line([(x0, y), (x1, y)], fill=DIM, width=2)
    s = spec.get("series")
    if not s:
        n = 40
        up = spec.get("trend", "up") == "up"
        s = [(1 if up else -1) * (i / n) * 0.8 + 0.10 * math.sin(i * 0.55) + 0.04 * math.sin(i * 1.9) for i in range(n)]
    lo, hi = min(s), max(s)
    rng = (hi - lo) or 1
    pts = [(x0 + i * (x1 - x0) / (len(s) - 1), y1 - 20 - (v - lo) / rng * (y1 - y0 - 60)) for i, v in enumerate(s)]
    d.polygon(pts + [(x1, y1), (x0, y1)], fill=(22, 22, 22))
    d.line(pts, fill=WHITE, width=7, joint="curve")
    ex, ey = pts[-1]
    d.ellipse([ex - 14, ey - 14, ex + 14, ey + 14], fill=WHITE)
    labels = spec.get("series_labels")
    if labels and len(labels) == len(s):
        lf = font(OSWALD, 26, 500)
        for (px, _), lab in zip(pts, labels):
            d.text((px, y1 + 12), lab, font=lf, fill=GREY, anchor="mt")


def render(spec, out):
    im = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(im)
    M = 64
    # logo, top-left: original black mark on its white tile
    logo = Image.open(f"{HERE}/logo_original.png").convert("RGB")
    lh = 104
    logo = logo.resize((lh, lh), Image.LANCZOS)
    mask = Image.new("L", (lh, lh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, lh - 1, lh - 1], radius=20, fill=255)
    im.paste(logo, (M, 50), mask)
    d.text((M + lh + 24, 50 + lh / 2), "FYNX", font=font(ANTON, 54), fill=WHITE, anchor="lm")
    # chart area
    draw_chart(d, (M, 230, W - M, 640), spec)
    if spec.get("stat"):
        sf = font(ANTON, 150)
        d.text((W - M, 210), spec["stat"], font=sf, fill=WHITE, anchor="ra",
               stroke_width=10, stroke_fill=BLACK)
        if spec.get("stat_label"):
            d.text((W - M, 390), spec["stat_label"], font=font(OSWALD, 30, 600), fill=GREY, anchor="ra",
                   stroke_width=6, stroke_fill=BLACK)
    # headline block, fitted to the space
    top, bottom = 700, H - 150
    words = tokens(spec["headline"])
    tag = spec.get("tag")
    for size in range(124, 50, -4):
        f = font(ANTON, size)
        gap, lh_ = size * 0.24, size * 1.22
        lines = layout(words, f, W - 2 * M, gap)
        tagh = (size * 0.9 + 20) if tag else 0
        if tagh + len(lines) * lh_ <= bottom - top:
            break
    total = tagh + len(lines) * lh_
    y = top + (bottom - top - total) / 2
    if tag:
        tf = font(ANTON, int(size * 0.9))
        d.text((W / 2, y), tag.upper() + ":", font=tf, fill=WHITE, anchor="mt")
        y += tagh
    _, ct, _, cb = d.textbbox((0, 0), "H", font=f)  # cap box
    pad = size * 0.10
    for line in lines:
        lw = sum(w for _, _, w in line) + gap * (len(line) - 1)
        x = (W - lw) / 2
        xs = []
        for w, hi, ww in line:
            xs.append(x); x += ww + gap
        # merged inverted boxes behind consecutive highlighted words
        i = 0
        while i < len(line):
            if line[i][1]:
                j = i
                while j + 1 < len(line) and line[j + 1][1]:
                    j += 1
                d.rectangle([xs[i] - pad, y + ct - pad, xs[j] + line[j][2] + pad, y + cb + pad], fill=WHITE)
                i = j + 1
            else:
                i += 1
        for (w, hi, ww), xx in zip(line, xs):
            d.text((xx, y), w, font=f, fill=BLACK if hi else WHITE)
        y += lh_
    # footer
    fy = H - 78
    ff = font(OSWALD, 28, 500)
    label = "FYNX"
    lw = ff.getlength(label)
    d.line([(M, fy), (W / 2 - lw / 2 - 24, fy)], fill=GREY, width=2)
    d.line([(W / 2 + lw / 2 + 24, fy), (W - M, fy)], fill=GREY, width=2)
    d.text((W / 2, fy), label, font=ff, fill=GREY, anchor="mm")
    if spec.get("source"):
        d.text((W / 2, H - 34), spec["source"], font=font(OSWALD, 22, 400), fill=(110, 110, 110), anchor="mm")
    im.save(out)


if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2])
