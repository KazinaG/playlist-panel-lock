#!/usr/bin/env python3
"""Shared helper that renders SVG at exact pixel sizes.

Raster scaling is never used: upscaling a small raster blurred the
lock's edges on the cover, so glyphs and the lock are rendered from
SVG in headless Chromium at the exact target size. Material Symbols
is Google's official icon set (Apache License 2.0); the glyph SVGs
are bundled in build/material_symbols/ with their provenance.
"""
import io
import os
import re

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
MS_DIR = os.path.join(HERE, "material_symbols")
CHROMIUM = (
    "/home/hatch/.cache/ms-playwright/chromium_headless_shell-1255"
    "/chrome-headless-shell-linux64/chrome-headless-shell"
)


def _path_d(svg_text):
    m = re.search(r'<path d="([^"]+)"', svg_text)
    assert m, "no <path d> in material symbol svg"
    return m.group(1)


class SvgRenderer:
    def __init__(self):
        from playwright.sync_api import sync_playwright

        self._pw = sync_playwright().start()
        self._browser = self._pw.chromium.launch(executable_path=CHROMIUM)
        self._page = self._browser.new_page()
        self._cache = {}

    def close(self):
        self._browser.close()
        self._pw.stop()

    def render(self, svg_markup, w, h):
        key = (svg_markup, w, h)
        if key in self._cache:
            return self._cache[key].copy()
        self._page.set_content(
            f"<html><body style='margin:0'>{svg_markup}</body></html>"
        )
        png = self._page.locator("svg").screenshot(omit_background=True)
        img = Image.open(io.BytesIO(png)).convert("RGBA")
        assert img.size == (w, h), f"svg render size {img.size} != {(w, h)}"
        self._cache[key] = img
        return img.copy()

    def glyph(self, name, size, color):
        with open(os.path.join(MS_DIR, name + ".svg")) as f:
            d = _path_d(f.read())
        fill = "#%02x%02x%02x" % color
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" '
            f'height="{size}" viewBox="0 -960 960 960" fill="{fill}">'
            f'<path d="{d}"/></svg>'
        )
        return self.render(svg, size, size)

    def lock(self, size, svg_path):
        with open(svg_path) as f:
            text = f.read()
        text = re.sub(
            r"<svg ", f'<svg width="{size}" height="{size}" ', text, count=1
        )
        return self.render(text, size, size)
