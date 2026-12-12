#!/usr/bin/env python3
"""README cover images (1280x640, JA/EN).

The margin system exists because a line once crept past the right
edge unnoticed: every line must end at least RIGHT_MARGIN inside the
canvas, the font shrinks to fit, and an assert re-checks every right
edge after drawing. The lock is rendered from SVG at the exact
display size, because upscaling the 128px raster blurred its edges.
"""
import os

from PIL import Image, ImageDraw, ImageFont

from glyphs import SvgRenderer

SS = 2
W, H = 1280 * SS, 640 * SS
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

WHITE = (255, 255, 255)
INK = (15, 15, 15)
SUB = (96, 96, 96)
# #1a73e8, the lock's blue: the product's single main color.
BLUE = (26, 115, 232)

TEXT_X = 400        # left edge of the text block (logical px)
RIGHT_MARGIN = 96   # mirrors the outer margin on the left side
MAX_TEXT_W = 1280 - TEXT_X - RIGHT_MARGIN  # 784

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if os.path.isdir(os.path.join(_ROOT, "store-assets")):
    ICON_SVG = os.path.join(_ROOT, "extension", "icons", "icon.svg")
    OUT = os.path.join(_ROOT, "store-assets")
else:
    ICON_SVG = os.path.join(_ROOT, "extension", "icons", "icon.svg")
    OUT = os.path.join(_ROOT, "repo", "store-assets")

TEXTS = {
    "ja": {
        "title": "プレイリストロック",
        "pitch": "ドラッグしても、並び替わらない。",
        "sub": "YouTubeのプレイリストパネルの誤ドラッグを止める、小さな Chrome 拡張",
        "label": "データ収集なし・通信なし",
    },
    "en": {
        "title": "Playlist Panel Lock",
        "pitch": "Drag all you want. Nothing reorders.",
        "sub": "A tiny Chrome extension that stops accidental drags in YouTube playlist panels",
        "label": "No data collection · No network requests",
    },
}


def F(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size * SS)


def text_w(text, size, bold=False):
    return F(size, bold).getlength(text) / SS


def fit_size(text, base, bold=False, floor=14):
    size = base
    while size > floor and text_w(text, size, bold) > MAX_TEXT_W:
        size -= 1
    return size


def make(lang, sub_size, icon):
    t = TEXTS[lang]
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    img.paste(icon, (96 * SS, 192 * SS), icon)
    d = ImageDraw.Draw(img)

    edges = []  # (name, right edge in logical px) for the margin assert

    def draw_line(name, text, y, size, bold, fill):
        d.text((TEXT_X * SS, y * SS), text, font=F(size, bold), fill=fill)
        edges.append((name, TEXT_X + text_w(text, size, bold)))

    d.rectangle([TEXT_X * SS, 200 * SS, 472 * SS, 206 * SS], fill=BLUE)
    draw_line("title", t["title"], 226, fit_size(t["title"], 56, True), True, INK)
    draw_line("pitch", t["pitch"], 314, fit_size(t["pitch"], 40, True), True, INK)
    draw_line("sub", t["sub"], 388, sub_size, False, SUB)
    label_size = fit_size(t["label"], 20, True)
    tw = text_w(t["label"], label_size, True)
    x0, y0 = TEXT_X, 452
    d.rounded_rectangle(
        [x0 * SS, y0 * SS, (x0 + tw + 48) * SS, (y0 + 52) * SS],
        radius=26 * SS, fill=INK,
    )
    d.text(((x0 + 24) * SS, (y0 + 11) * SS), t["label"],
           font=F(label_size, True), fill=WHITE)
    edges.append(("pill", x0 + tw + 48))

    limit = 1280 - RIGHT_MARGIN
    for name, edge in edges:
        margin = 1280 - edge
        print(f"  [{lang}] {name}: right edge {edge:.0f}, right margin {margin:.0f}")
        assert edge <= limit, (
            f"{lang} {name}: right edge {edge:.0f} exceeds the margin limit {limit}"
        )

    img = img.resize((1280, 640), Image.LANCZOS)
    name = "cover.ja.png" if lang == "ja" else "cover.png"
    img.save(f"{OUT}/{name}", optimize=True)
    print("wrote", name)


if __name__ == "__main__":
    # One shared sub size for both languages, so the two covers match.
    sub_size = min(
        fit_size(TEXTS["en"]["sub"], 24),
        fit_size(TEXTS["ja"]["sub"], 24),
    )
    print("sub font size (shared):", sub_size)
    renderer = SvgRenderer()
    try:
        icon = renderer.lock(256 * SS, ICON_SVG)
        make("en", sub_size, icon)
        make("ja", sub_size, icon)
    finally:
        renderer.close()
