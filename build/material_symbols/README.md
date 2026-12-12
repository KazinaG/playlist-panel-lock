# Material Symbols glyphs (bundled)

The SVGs in this folder are the actual glyphs from Google's official icon
set **Material Symbols** (Outlined style; Filled only for
`schedule_fill1`). They are bundled so that the store screenshot mocks can
use the real icons that appear in YouTube's UI, instead of hand-drawn
imitations.

- Source: official Google Fonts distribution
  `https://fonts.gstatic.com/s/i/short-term/release/materialsymbolsoutlined/<name>/default/24px.svg`
  (for `schedule_fill1`: `.../<name>/fill1/24px.svg`)
- Retrieved: 2026-12-11
- License: Apache License 2.0 (the distribution terms for Material Symbols / Material Icons)
  https://developers.google.com/fonts/docs/material_symbols
- Usage: `build/glyphs.py` reads the SVG paths, renders them at the exact
  display pixel size, and passes them to `build/make_screenshots.py`

The YouTube wordmark (logo lettering) is not reproduced, following the
trademark handling in DECISIONS section 16. That is treated as a separate
matter from the use of Material Symbols, which are generic UI glyphs.
For the Shorts rows, the Material Symbols `smart_display` glyph is used
instead of YouTube's own Shorts mark (the same dividing line).
