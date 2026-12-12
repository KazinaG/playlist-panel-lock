#!/usr/bin/env python3
"""Store screenshots (1280x800, JA/EN) drawn as mock recreations.

Why mocks: the real Watch Later list is private, so the scenes are
rebuilt with dummy videos only and labelled as mocks inside the image.
Why real glyphs: hand-drawn imitations of the YouTube UI read as fake;
the Material Symbols glyphs (build/material_symbols/, Apache License
2.0) and the lock icon are rendered from SVG at the exact display
size, because raster scaling blurs. The YouTube wordmark is not
reproduced (trademark); generic UI glyphs are a different matter.
Light theme throughout: the public surface defaults to light
(YouTube's default theme, and the store page itself is light), so the
scenes are drawn in the light theme. Drawn at 2x and reduced. Paths
resolve from this script's location, so it runs from either build/
folder.
"""
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageFilter

from glyphs import SvgRenderer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if os.path.isdir(os.path.join(ROOT, "store-assets")):
    # inside the repository (repo/build/)
    ICON_SVG = os.path.join(ROOT, "extension", "icons", "icon.svg")
    ICON_PNG = os.path.join(ROOT, "extension", "icons", "icon128.png")
    OUT = os.path.join(ROOT, "store-assets")
else:
    # workspace build/ (playlist-panel-lock/build/)
    ICON_SVG = os.path.join(ROOT, "extension", "icons", "icon.svg")
    ICON_PNG = os.path.join(ROOT, "extension", "icons", "icon128.png")
    OUT = os.path.join(ROOT, "repo", "store-assets")

SS = 2
W, H = 1280 * SS, 800 * SS
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

INK = (15, 15, 15)
SUB = (96, 96, 96)
LINE = (229, 229, 229)
WHITE = (255, 255, 255)
GRIP = (120, 120, 120)

R = None  # SvgRenderer, created in __main__

STILLS = [
    ((64, 74, 88), (30, 34, 40)),
    ((88, 74, 58), (40, 32, 24)),
    ((52, 72, 64), (24, 34, 30)),
    ((76, 56, 68), (34, 24, 30)),
]
DUR = ["12:34", "8:05", "25:41", "3:57"]

STR = {
    "ja": dict(
        search="検索",
        panel_title="後で見る",
        row_title="ダミー動画タイトル その{}",
        channel="ダミーチャンネル",
        row_meta="再生回数 0 回 • 1 日前",
        disclaimer="画面は再現モックです（動画はすべてダミーです）",
        pill1=("ドラッグしても並び替わりません",
               "並び替えが「手動」に切り替わることもありません"),
        watch_title="ダミー動画タイトル その1",
        watch_channel="ダミーチャンネル",
        watch_subs="チャンネル登録者数 0 人",
        watch_meta="再生回数 0 回 • 1 日前",
        watch_desc="これはダミーの説明文です。",
        panel_private="非公開",
        panel_user_pos="ダミーユーザー • 1/7",
        popup_name="プレイリストロック",
        popup_panel_label="視聴画面のパネル",
        popup_panel_note="オフにすると並び替えができます。",
        pill2=("ツールバーからオン／オフ",
               "オフにすると並び替えができます"),
        suffix=".ja",
    ),
    "en": dict(
        search="Search",
        panel_title="Watch Later",
        row_title="Dummy video title No. {}",
        channel="Dummy channel",
        row_meta="0 views • 1 day ago",
        disclaimer="Mock recreation (all videos are dummies)",
        pill1=("Dragging won't reorder",
               "The sort won't switch to \"Manual\" either"),
        watch_title="Dummy video title No. 1",
        watch_channel="Dummy channel",
        watch_subs="0 subscribers",
        watch_meta="0 views • 1 day ago",
        watch_desc="This is a dummy description.",
        panel_private="Private",
        panel_user_pos="Dummy user • 1/7",
        popup_name="Playlist Panel Lock",
        popup_panel_label="Watch page panel",
        popup_panel_note="Turn off to allow reordering.",
        pill2=("On or off from the toolbar",
               "Turn it off when you want to reorder"),
        suffix="",
    ),
}


def F(size, bold=False):
    return ImageFont.truetype(BOLD if bold else REG, size * SS)


def t(d, xy, s, size, fill=INK, bold=False, anchor="la"):
    d.text((xy[0] * SS, xy[1] * SS), s, font=F(size, bold), fill=fill, anchor=anchor)


def rr(d, box, r, **kw):
    d.rounded_rectangle([box[0] * SS, box[1] * SS, box[2] * SS, box[3] * SS], radius=r * SS, **kw)


def pg(img, name, x, y, size, color=INK):
    g = R.glyph(name, size * SS, color)
    img.paste(g, (x * SS, y * SS), g)


def plock(img, x, y, size):
    g = R.lock(size * SS, ICON_SVG)
    img.paste(g, (x * SS, y * SS), g)


def vgrad(size, top, bottom):
    w, h = size
    base = Image.new("RGB", (1, h))
    for y in range(h):
        f = y / max(1, h - 1)
        base.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * f) for i in range(3)))
    return base.resize((w, h))


def still(d_img, x, y, w, h, idx, durs=None):
    top, bottom = STILLS[idx % len(STILLS)]
    g = vgrad((w * SS, h * SS), top, bottom)
    mask = Image.new("L", (w * SS, h * SS), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, w * SS, h * SS], radius=8 * SS, fill=255)
    d_img.paste(g, (x * SS, y * SS), mask)
    d = ImageDraw.Draw(d_img, "RGBA")
    label = (durs or DUR)[idx % len(durs or DUR)]
    tw = d.textlength(label, font=F(11))
    bx1, by1 = x + w - 6, y + h - 24
    bx0 = bx1 - tw / SS - 10
    d.rounded_rectangle([bx0 * SS, by1 * SS, bx1 * SS, (by1 + 18) * SS], radius=4 * SS, fill=(0, 0, 0, 204))
    d.text(((bx0 + 5) * SS, (by1 + 2) * SS), label, font=F(11), fill=WHITE)


DUR7 = DUR + ["6:24", "30:22", "53:17"]
BG = (255, 255, 255)       # page ground (YouTube light theme)
PANEL = (255, 255, 255)    # panel ground
ROW_HL = (242, 242, 242)   # now-playing row / description box
TXT = (15, 15, 15)         # main text
TSUB = (96, 96, 96)        # sub text


def header_light(img, L):
    d = ImageDraw.Draw(img)
    pg(img, "menu", 16, 16, 24, color=TXT)
    d = ImageDraw.Draw(img)
    # The wordmark is not reproduced (trademark): a blank placeholder.
    rr(d, (56, 16, 140, 40), 6, fill=(242, 242, 242))
    rr(d, (400, 12, 830, 44), 16, fill=WHITE, outline=(204, 204, 204), width=SS)
    rr(d, (766, 12, 830, 44), 16, fill=(248, 248, 248))
    d.rectangle([766 * SS, 13 * SS, 800 * SS, 43 * SS], fill=(248, 248, 248))
    pg(img, "search", 786, 16, 24, color=TXT)
    d = ImageDraw.Draw(img)
    t(d, (420, 19), L["search"], 14, fill=(136, 136, 136))
    d.ellipse([848 * SS, 12 * SS, 880 * SS, 44 * SS], fill=(249, 249, 249))
    pg(img, "mic", 854, 18, 20, color=TXT)
    pg(img, "notifications", 1139, 16, 24, color=TXT)
    d = ImageDraw.Draw(img)
    d.ellipse([(1200 - 13) * SS, 15 * SS, (1200 + 13) * SS, 41 * SS], fill=(95, 99, 104))


# One shared placement for the annotation pill: every scene anchors
# the pill by its right and bottom edges at fixed insets from the
# image corner, so the annotation never jumps between scenes or
# languages (per-scene centers put it bottom-right in one shot and
# bottom-center in the next).
PILL_RIGHT_INSET = 43
PILL_BOTTOM_INSET = 44


def pill(img, title, sub=None):
    # Ink pill with white text: the single annotation form. The lock
    # sits on a white chip so the ink glyph stays readable on the ink
    # pill itself.
    d = ImageDraw.Draw(img)
    tw = d.textlength(title, font=F(20, True))
    if sub:
        tw = max(tw, d.textlength(sub, font=F(13)) + 30)
    w = int(tw / SS) + 96
    h = 84 if sub else 64
    x = W // SS - PILL_RIGHT_INSET - w
    y = H // SS - PILL_BOTTOM_INSET - h
    rr(d, (x, y, x + w, y + h), 16, fill=INK)
    rr(d, (x + 16, y + (h - 40) // 2, x + 56, y + (h - 40) // 2 + 40), 9, fill=WHITE)
    pg(img, "lock", x + 24, y + (h - 40) // 2 + 8, 24, color=INK)
    d = ImageDraw.Draw(img)
    t(d, (x + 70, y + 14), title, 20, fill=WHITE, bold=True)
    if sub:
        t(d, (x + 70, y + 48), sub, 13, fill=(190, 190, 190))
    return x + w


# Pointer shape ported from Smart Bookmark Sorter's store-asset
# generator (STORE_POPUP_OVERLAY_CURSOR): the polygon is defined by
# three corner points plus a notch cut into the tail edge, instead of
# imitating the classic OS arrow, which read as a stock glyph pasted
# onto the scene. Geometry and paint are SBS's own (ink fill, white
# stroke); only the placement is decided per scene here.
CURSOR = dict(
    pixel_w=28, pixel_h=38,
    view_w=20.0, view_h=28.0,
    tip=(2.4, 2.4),
    left_bottom=(2.4, 24.2),
    right_bottom=(17.8, 17.8),
    notch_depth=3.6,
    stroke=1.95,
    fill=(29, 29, 34),
)


def cursor_polygon():
    # Points in rendered pixels with the tip at the origin. The notch
    # point sits notch_depth inward from the tail edge's midpoint,
    # toward the tip (SBS's construction, unchanged).
    sx = CURSOR["pixel_w"] / CURSOR["view_w"]
    sy = CURSOR["pixel_h"] / CURSOR["view_h"]
    tip, lb, rb = CURSOR["tip"], CURSOR["left_bottom"], CURSOR["right_bottom"]
    mid = ((lb[0] + rb[0]) / 2, (lb[1] + rb[1]) / 2)
    vx, vy = tip[0] - mid[0], tip[1] - mid[1]
    ln = (vx * vx + vy * vy) ** 0.5
    notch = (mid[0] + vx / ln * CURSOR["notch_depth"],
             mid[1] + vy / ln * CURSOR["notch_depth"])
    return [((x - tip[0]) * sx, (y - tip[1]) * sy) for x, y in (tip, lb, notch, rb)]


def draw_cursor(img, tip_x, tip_y):
    # Own layer so the soft shadow can blur without touching the
    # scene; pasted with the polygon's tip on (tip_x, tip_y).
    pad = 10
    lw = (CURSOR["pixel_w"] + 2 * pad) * SS
    lh = (CURSOR["pixel_h"] + 2 * pad) * SS
    layer = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    poly = [((pad + px) * SS, (pad + py) * SS) for px, py in cursor_polygon()]
    sd = ImageDraw.Draw(layer)
    sd.polygon([(x, y + 3 * SS) for x, y in poly], fill=(15, 15, 15, 90))
    layer = layer.filter(ImageFilter.GaussianBlur(2 * SS))
    d = ImageDraw.Draw(layer)
    d.polygon(poly, fill=CURSOR["fill"] + (255,))
    w = max(1, round(CURSOR["stroke"] * (CURSOR["pixel_w"] / CURSOR["view_w"]) * SS))
    d.line(poly + [poly[0]], fill=WHITE + (255,), width=w, joint="curve")
    img.paste(layer, ((tip_x - pad) * SS, (tip_y - pad) * SS), layer)


def panel_scene(L, drag=True):
    # Returned unannotated at full size because the popup shot reuses
    # this scene as its background. The popup shot passes drag=False:
    # the drag attempt is the panel shot's story, and left in the
    # background it fights the popup shot's own point.
    img = Image.new("RGB", (W, H), BG)
    header_light(img, L)
    d = ImageDraw.Draw(img)

    still(img, 24, 72, 760, 428, 0)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([370 * SS, 252 * SS, 438 * SS, 320 * SS], fill=(0, 0, 0, 150))
    pg(img, "play_arrow", 384, 266, 40, color=WHITE)
    d = ImageDraw.Draw(img)
    t(d, (24, 514), L["watch_title"], 18, fill=TXT, bold=True)
    d.ellipse([24 * SS, 546 * SS, 60 * SS, 582 * SS], fill=(95, 99, 104))
    t(d, (72, 548), L["watch_channel"], 14, fill=TXT, bold=True)
    t(d, (72, 568), L["watch_subs"], 12, fill=TSUB)
    rr(d, (24, 596, 784, 652), 12, fill=ROW_HL)
    t(d, (40, 608), L["watch_meta"], 13, fill=TXT)
    t(d, (40, 628), L["watch_desc"], 13, fill=TSUB)

    rr(d, (808, 72, 1256, 652), 12, fill=PANEL, outline=LINE, width=SS)
    t(d, (824, 88), L["panel_title"], 16, fill=TXT, bold=True)
    pg(img, "close", 1222, 86, 24, color=TXT)
    pg(img, "lock", 824, 117, 14, color=TSUB)
    d = ImageDraw.Draw(img)
    t(d, (843, 116), L["panel_private"] + "   " + L["panel_user_pos"], 12, fill=TSUB)
    pg(img, "repeat", 824, 142, 20, color=TXT)
    pg(img, "shuffle", 858, 142, 20, color=TXT)
    d = ImageDraw.Draw(img)
    d.line([824 * SS, 176 * SS, 1240 * SS, 176 * SS], fill=LINE, width=SS)

    rows_top = 184
    blocked = 2  # the row shown mid drag attempt (see drag_attempt)
    for i in range(7):
        y = rows_top + i * 64
        if drag and i == blocked:
            rr(d, (816, y, 1248, y + 56), 8, fill=ROW_HL)
        if i == 0:
            rr(d, (816, y, 1248, y + 56), 8, fill=ROW_HL)
            pg(img, "play_arrow", 838, y + 20, 16, color=TXT)
        else:
            t(d, (846, y + 20), str(i + 1), 13, fill=TSUB, anchor="ma")
        still(img, 866, y + 4, 100, 56, i, durs=DUR7)
        d = ImageDraw.Draw(img)
        t(d, (978, y + 8), L["row_title"].format(i + 1), 14, fill=TXT, bold=True)
        t(d, (978, y + 33), L["channel"], 12, fill=TSUB)
    if drag:
        y = rows_top + blocked * 64
        pg(img, "drag_indicator", 819, y + 21, 18, color=GRIP)
        d = ImageDraw.Draw(img)
        drag_attempt(img, d, 828, y)
    return img


def drag_attempt(img, d, cx, y):
    # The drag attempt itself, drawn instead of framing the row: a
    # dashed pull arrow rises from the row's grip and ends in empty
    # space, and the pointer sits on the grip, while the row stays
    # exactly in its slot (same highlight as a hovered row, no offset,
    # numbers untouched). The pill carries the words; the picture
    # shows the attempt and the row not following.
    top, bottom = y - 38, y + 14
    yy = top
    while yy < bottom:
        d.line([cx * SS, yy * SS, cx * SS, min(yy + 6, bottom) * SS],
               fill=GRIP, width=2 * SS)
        yy += 11
    d.polygon([(cx - 6) * SS, (top + 9) * SS, (cx + 6) * SS, (top + 9) * SS,
               cx * SS, top * SS], fill=GRIP)
    # Pointer tip on the grip's lower right so the grip dots stay
    # visible beside it.
    draw_cursor(img, cx + 5, y + 33)


def deemphasize(img, saturation, contrast, veil_alpha):
    # Push a region back one hierarchy level: less saturation, less
    # contrast, and a thin white veil. Visual hierarchy gives a view
    # one focal point; emphasis is relative, so the lead element is
    # made to lead by receding everything else, not by decorating
    # the lead (Chrome Web Store listing guidance: screenshots focus
    # on the core feature; NN/g visual hierarchy: one focal point,
    # three levels at most). What stays at full strength after this
    # is the focal point; what is veiled drops to background level.
    out = ImageEnhance.Color(img).enhance(saturation)
    out = ImageEnhance.Contrast(out).enhance(contrast)
    veil = Image.new("RGB", out.size, WHITE)
    return Image.blend(out, veil, veil_alpha / 255)


def shot_panel(L):
    img = panel_scene(L)
    # This scene already has its one focal point (the dragged row
    # inside the panel) and passes as is; the same receding treatment
    # is applied lightly to the panel's outside only, where the dark
    # player area carries extra weight by sheer size. The panel and
    # the pill keep full strength, so the structure does not change.
    soft = deemphasize(img, 0.6, 0.9, 55)
    mask = Image.new("L", (W, H), 255)
    md = ImageDraw.Draw(mask)
    md.rectangle([808 * SS, 72 * SS, 1256 * SS, 652 * SS], fill=0)
    img = Image.composite(soft, img, mask)
    pill(img, *L["pill1"])
    d = ImageDraw.Draw(img)
    t(d, (24, 768), L["disclaimer"], 12, fill=TSUB)
    return img.resize((1280, 800), Image.LANCZOS)


def shot2(L):
    img = panel_scene(L, drag=False)
    # One message: the lock is toggled in the toolbar popup. The
    # whole page behind it (player, panel list, header) recedes one
    # level so the popup is the only element at full strength; the
    # pill stays second as the caption. With the background receded,
    # the popup overlapping the panel's head reads as a real popup
    # lying on the page instead of two surfaces fighting.
    img = deemphasize(img, 0.45, 0.82, 95)
    plock(img, 1235, 13, 30)
    # Popup mock at the real size (320x116, one switch) and in the
    # light theme, matching the verified real popup: white surface,
    # the same header icon in both themes, and the light-theme switch
    # (ink track, white thumb, ink check).
    PX, PY, PW, PH = 928, 60, 320, 116
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([(PX + 4) * SS, (PY + 6) * SS, (PX + PW + 4) * SS, (PY + PH + 6) * SS],
                         radius=12 * SS, fill=(0, 0, 0, 60))
    shadow = shadow.filter(ImageFilter.GaussianBlur(5 * SS))
    img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")
    d = ImageDraw.Draw(img)
    rr(d, (PX, PY, PX + PW, PY + PH), 12, fill=WHITE, outline=(224, 224, 224), width=SS)
    hicon = Image.open(ICON_PNG).convert("RGBA").resize((20 * SS, 20 * SS), Image.LANCZOS)
    img.paste(hicon, ((PX + 16) * SS, (PY + 16) * SS), hicon)
    d = ImageDraw.Draw(img)
    t(d, (PX + 44, PY + 19), L["popup_name"], 14, fill=TXT, bold=True)
    label, note, top = L["popup_panel_label"], L["popup_panel_note"], PY + 52
    t(d, (PX + 16, top), label, 16, fill=TXT)
    t(d, (PX + 16, top + 26), note, 12, fill=TSUB)
    cy = top + 21
    d.rounded_rectangle([(PX + 252) * SS, (cy - 16) * SS, (PX + 304) * SS, (cy + 16) * SS],
                        radius=16 * SS, fill=INK)
    d.ellipse([(PX + 276) * SS, (cy - 12) * SS, (PX + 300) * SS, (cy + 12) * SS], fill=WHITE)
    pg(img, "check", PX + 280, cy - 8, 16, color=INK)
    # The pointer sits on the switch's thumb: this scene's one point
    # is that the lock is operated here, in the popup.
    draw_cursor(img, PX + 288, cy)
    d = ImageDraw.Draw(img)
    pill(img, *L["pill2"])
    d = ImageDraw.Draw(img)
    t(d, (24, 768), L["disclaimer"], 12, fill=TSUB)
    return img.resize((1280, 800), Image.LANCZOS)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    R = SvgRenderer()
    try:
        for lang in ("ja", "en"):
            L = STR[lang]
            sfx = L["suffix"]
            shot_panel(L).save(f"{OUT}/screenshot-1-panel{sfx}.png", optimize=True)
            print("wrote", f"screenshot-1-panel{sfx}")
            shot2(L).save(f"{OUT}/screenshot-2-toggle-popup{sfx}.png", optimize=True)
            print("wrote", f"screenshot-2-toggle-popup{sfx}")
    finally:
        R.close()
