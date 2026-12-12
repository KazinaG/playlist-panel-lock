#!/usr/bin/env python3
"""The extension icon: a superellipse padlock with two grooves (rows).

Two variants exist because one geometry cannot serve both surfaces:
the store variant keeps the store's padded layout, while the toolbar
variant fills the canvas \u2014 with the store padding, the glyph measured
only 8x10 px of ink at 16 px and read smaller than neighbouring
extension icons.

The body is one flat colour, #1a73e8 (Chrome's standard blue), with
no light treatment. The earlier ink-black body (#0f0f0f) could not
stand on dark surfaces by itself, so versions 1.3.9-1.3.14 went into
a white glow laid around and inside the silhouette; the colour
change removes that need at the root. A mid-tone blue stands on
light and dark backgrounds alike, and the counters (the shackle
opening, the two grooves) stay transparent, so the background shows
through them and the meaning-bearing shapes read on both themes.
One colour also means one face everywhere: no theme variant in the
toolbar, and none in the popup header either.

The toolbar glyph keeps the geometry settled in v1.3.14: an ink
height of 118 on the 128 canvas (a 5 px margin top and bottom), the
size whose height sits inside the neighbouring toolbar icons' range
at real size.
"""
import math
import os

from PIL import Image, ImageDraw

S = 8
BASE = 128
W = BASE * S

INK = (26, 115, 232, 255)   # #1a73e8

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
if os.path.isdir(os.path.join(_ROOT, "store-assets")):
    # inside the repository (repo/build/)
    OUT_DIRS = [os.path.join(_ROOT, "extension", "icons")]
    STORE_DIR = os.path.join(_ROOT, "store-assets")
else:
    # workspace build/ (playlist-panel-lock/build/)
    OUT_DIRS = [
        os.path.join(_ROOT, "extension", "icons"),
        os.path.join(_ROOT, "repo", "extension", "icons"),
    ]
    STORE_DIR = os.path.join(_ROOT, "repo", "store-assets")

# base geometry (128 grid): the store variant
BASE_SPECS = dict(
    body=dict(cx=64, cy=76, a=33, b=24, n=4.2),
    shackle_out=dict(cx=64, cy=52, a=23, b=25, n=3.0),
    shackle_in=dict(cx=64, cy=52, a=13.5, b=15.5, n=3.0),
    leg=10,
    grooves=[dict(cx=64, cy=69, a=19, b=3.2, n=6.0),
             dict(cx=64, cy=83, a=19, b=3.2, n=6.0)],
)

# glyph bbox of the base geometry: x 31..97, y 27..100 -> centre (64, 63.5),
# size 66x73. Toolbar variant scales it to height 118 around the canvas
# centre (ink 107x118 on the 128 canvas, a 5 px margin top and bottom).
GLYPH_CX, GLYPH_CY = 64.0, 63.5
TOOLBAR_K = 118.0 / 73.0


def scale_specs(specs, k):
    def tf(d):
        return dict(cx=64 + (d["cx"] - GLYPH_CX) * k,
                    cy=64 + (d["cy"] - GLYPH_CY) * k,
                    a=d["a"] * k, b=d["b"] * k, n=d["n"])
    return dict(body=tf(specs["body"]),
                shackle_out=tf(specs["shackle_out"]),
                shackle_in=tf(specs["shackle_in"]),
                leg=specs["leg"] * k,
                grooves=[tf(g) for g in specs["grooves"]])


TOOLBAR_SPECS = scale_specs(BASE_SPECS, TOOLBAR_K)


def se_point(cx, cy, a, b, n, t):
    c, s = math.cos(t), math.sin(t)
    x = cx + a * math.copysign(abs(c) ** (2.0 / n), c)
    y = cy + b * math.copysign(abs(s) ** (2.0 / n), s)
    return (x, y)


def se_loop(cx, cy, a, b, n, steps=144):
    return [se_point(cx, cy, a, b, n, 2 * math.pi * i / steps) for i in range(steps)]


def se_arch(cx, cy, a, b, n, leg, steps=96):
    """Top half of a superellipse (from angle pi to 0, i.e. left point over
    the top to the right point), then straight legs down. At the side points
    the superellipse tangent is vertical, so the legs join tangent-continuously."""
    # angles pi..2*pi have sin <= 0, which in image coordinates (y down)
    # is the half above the spring line
    pts = [se_point(cx, cy, a, b, n, math.pi + math.pi * i / steps) for i in range(steps + 1)]
    pts.append((cx + a, cy + leg))
    pts.append((cx - a, cy + leg))
    return pts


def scaled(pts, k=S):
    return [(x * k, y * k) for x, y in pts]


def build_masks(specs=TOOLBAR_SPECS):
    m = Image.new("L", (W, W), 0)
    d = ImageDraw.Draw(m)
    d.polygon(scaled(se_arch(**specs["shackle_out"], leg=specs["leg"])), fill=255)
    d.polygon(scaled(se_arch(**specs["shackle_in"], leg=specs["leg"])), fill=0)
    d.polygon(scaled(se_loop(**specs["body"])), fill=255)
    for g in specs["grooves"]:
        d.polygon(scaled(se_loop(**g)), fill=0)
    # counter mask (opening + grooves), returned for callers that
    # need the counter geometry
    c = Image.new("L", (W, W), 0)
    cd = ImageDraw.Draw(c)
    cd.polygon(scaled(se_arch(**specs["shackle_in"], leg=specs["leg"])), fill=255)
    for g in specs["grooves"]:
        cd.polygon(scaled(se_loop(**g)), fill=255)
    return m, c


def render(specs=TOOLBAR_SPECS):
    mask, _counter = build_masks(specs)
    # One flat colour and nothing under it: the colour stands on
    # both themes by itself, so there is no glow layer to build.
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ink = Image.new("RGBA", (W, W), INK)
    ink.putalpha(mask)
    img.alpha_composite(ink)
    return img.resize((BASE, BASE), Image.LANCZOS)


# ---------- SVG path generation (same sampled points, Catmull-Rom -> Bezier) ----------

def smooth_path(pts, closed=True):
    def fmt(p):
        return f"{p[0]:.1f} {p[1]:.1f}"
    if closed:
        ext = [pts[-1]] + list(pts) + [pts[0], pts[1]]
    else:
        ext = [pts[0]] + list(pts) + [pts[-1]]
    out = [f"M{fmt(ext[1])}"]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(f"C{fmt(c1)} {fmt(c2)} {fmt(p2)}")
    if closed:
        out.append("z")
    return " ".join(out)


def arch_path(spec, leg):
    pts = se_arch(**spec, leg=leg, steps=48)
    curve = smooth_path(pts[:-2], closed=False)
    cx, a = spec["cx"], spec["a"]
    cy = spec["cy"]
    return f"{curve} L{cx + a:.1f} {cy + leg:.1f} L{cx - a:.1f} {cy + leg:.1f} z"


def svg_text(specs):
    arch = f'<path fill-rule="evenodd" d="{arch_path(specs["shackle_out"], specs["leg"])} {arch_path(specs["shackle_in"], specs["leg"])}"/>'
    body_pts = se_loop(**specs["body"], steps=72)
    body = smooth_path(body_pts)
    grooves = " ".join(smooth_path(se_loop(**g, steps=48)) for g in specs["grooves"])
    body_path = f'<path fill-rule="evenodd" d="{body} {grooves}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <!-- One flat colour (#1a73e8) and no light treatment: the colour
       stands on light and dark backgrounds by itself, and the
       counters stay transparent so the background shows through. -->
  <g fill="#1a73e8">
    {arch}
    {body_path}
  </g>
</svg>
'''


def main():
    # toolbar variant -> the packaged icons
    tb = render(TOOLBAR_SPECS)
    svg = svg_text(TOOLBAR_SPECS)
    for size, name in ((128, "icon128.png"), (48, "icon48.png"),
                       (32, "icon32.png"), (16, "icon16.png")):
        out = tb.resize((size, size), Image.LANCZOS)
        for d in OUT_DIRS:
            os.makedirs(d, exist_ok=True)
            out.save(os.path.join(d, name))
        print("wrote", name)
    for d in OUT_DIRS:
        with open(os.path.join(d, "icon.svg"), "w", encoding="utf-8") as f:
            f.write(svg)
    print("wrote icon.svg (toolbar variant)")

    # store variant -> store-assets only (uploaded separately at listing time)
    st = render(BASE_SPECS)
    os.makedirs(STORE_DIR, exist_ok=True)
    st.save(os.path.join(STORE_DIR, "icon128-store.png"))
    with open(os.path.join(STORE_DIR, "icon-store.svg"), "w", encoding="utf-8") as f:
        f.write(svg_text(BASE_SPECS))
    print("wrote store-assets/icon128-store.png + icon-store.svg")


if __name__ == "__main__":
    main()
