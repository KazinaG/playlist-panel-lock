#!/usr/bin/env python3
"""Small promo tile (440x280, EN) for the Chrome Web Store.

The cover composition (white ground, lock on the left, blue rule,
title, pitch, ink pill) re-laid-out for the 440x280 frame instead of
shrunk: at this size the gray sub line would be illegible, so it is
dropped and the remaining elements get the room. English only,
because the dashboard has a single all-languages slot for this tile.
Same margin discipline as make_cover.py: every right edge is
asserted against the right margin after drawing.
"""
import os

from PIL import Image, ImageDraw, ImageFont

from glyphs import SvgRenderer

SS = 3
W, H = 440, 280
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

WHITE = (255, 255, 255)
INK = (15, 15, 15)
# #1a73e8, the lock's blue: the product's single main color.
BLUE = (26, 115, 232)

MARGIN = 24
ICON = 136
ICON_X, ICON_Y = MARGIN, 30
TEXT_X = MARGIN + ICON + 22          # 182
TEXT_LIMIT = W - MARGIN              # right edges must stay <= 416

TITLE_LINES = ["Playlist Panel", "Lock"]
PITCH_LINES = ["Drag all you want.", "Nothing reorders."]
LABEL = "No data collection · No network requests"

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
ICON_SVG = os.path.join(_ROOT, "extension", "icons", "icon.svg")
OUT = os.path.join(_ROOT, "store-assets", "promo-tile-small.png")


def F(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, int(size * SS))


def text_w(text, size, bold=False):
    return F(size, bold).getlength(text) / SS


def fit_size(text, base, max_w, bold=False, floor=10):
    size = base
    while size > floor and text_w(text, size, bold) > max_w:
        size -= 0.5
    return size


def main():
    renderer = SvgRenderer()
    try:
        icon = renderer.lock(ICON * SS, ICON_SVG)
    finally:
        renderer.close()

    img = Image.new("RGB", (W * SS, H * SS), WHITE)
    img.paste(icon, (ICON_X * SS, ICON_Y * SS), icon)
    d = ImageDraw.Draw(img)

    edges = []

    def draw_line(name, text, x, y, size, bold, fill):
        d.text((x * SS, y * SS), text, font=F(size, bold), fill=fill)
        edges.append((name, x + text_w(text, size, bold)))

    max_text_w = TEXT_LIMIT - TEXT_X
    d.rectangle([TEXT_X * SS, 40 * SS, (TEXT_X + 38) * SS, 45 * SS], fill=BLUE)

    title_size = min(fit_size(t, 32, max_text_w, True) for t in TITLE_LINES)
    draw_line("title1", TITLE_LINES[0], TEXT_X, 56, title_size, True, INK)
    draw_line("title2", TITLE_LINES[1], TEXT_X, 56 + title_size * 1.22,
              title_size, True, INK)

    pitch_size = min(fit_size(t, 16, max_text_w, True) for t in PITCH_LINES)
    draw_line("pitch1", PITCH_LINES[0], TEXT_X, 148, pitch_size, True, INK)
    draw_line("pitch2", PITCH_LINES[1], TEXT_X, 148 + pitch_size * 1.3,
              pitch_size, True, INK)

    label_size = fit_size(LABEL, 15, W - 2 * MARGIN - 40, True)
    tw = text_w(LABEL, label_size, True)
    pill_w, pill_h, pill_y = tw + 40, 38, 212
    d.rounded_rectangle(
        [MARGIN * SS, pill_y * SS, (MARGIN + pill_w) * SS,
         (pill_y + pill_h) * SS],
        radius=(pill_h / 2) * SS, fill=INK,
    )
    d.text(((MARGIN + pill_w / 2) * SS, (pill_y + pill_h / 2) * SS),
           LABEL, font=F(label_size, True), fill=WHITE, anchor="mm")
    edges.append(("pill", MARGIN + pill_w))

    for name, edge in edges:
        margin = W - edge
        print(f"  {name}: right edge {edge:.0f}, right margin {margin:.0f}")
        assert edge <= TEXT_LIMIT, f"{name}: right edge {edge:.0f} > {TEXT_LIMIT}"

    img = img.resize((W, H), Image.LANCZOS)
    img.save(OUT, optimize=True)
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
