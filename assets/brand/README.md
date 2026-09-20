# Hadaf Track — logo & brand assets

The mark is a target (**هدف**) with a growth track curving into the bullseye:
the ads performance you follow, landing on the goal. The rings are cut away
around the track, so the clearance is part of the artwork and the logo stays
legible on any background — no white box needed.

## Files

| File | Use |
| --- | --- |
| `hadaf-track-logo.svg` / `.png` | Primary horizontal lockup, light backgrounds |
| `hadaf-track-logo-dark.svg` / `.png` | Same lockup for dark backgrounds |
| `hadaf-track-logo-ar.svg` / `.png` | Bilingual lockup with **هدف تراك**, light backgrounds |
| `hadaf-track-logo-ar-dark.svg` / `.png` | Bilingual lockup, dark backgrounds |
| `hadaf-track-mark.svg` / `.png` | Symbol only (navy), for tight spaces |
| `hadaf-track-mark-white.svg` / `.png` | Symbol only (white), for dark/coloured fills |
| `hadaf-track-icon.svg`, `-256/-512/-1024.png` | App / avatar icon on the navy tile |

PNGs are transparent except the icon tiles. All SVG text is converted to
outlines, so nothing depends on a font being installed.

## Colours

| Token | Hex | Use |
| --- | --- | --- |
| Ink | `#0B2239` | Rings, "HADAF", icon tile |
| Ink soft | `#5C7086` | "TRACK", Arabic subline, secondary text |
| Track start | `#2BD9A8` | Gradient start (bottom-left of the track) |
| Track end | `#0AA5C4` | Gradient end, bullseye dot |
| Paper | `#FFFFFF` | Knockout lockup, icon mark |

Typography: **Manrope** — ExtraBold for `HADAF`, Medium (+16% tracking) for
`TRACK`; **Tajawal** Bold for the Arabic subline.

## Usage

- Keep clear space around the lockup of at least the height of the bullseye dot.
- Minimum sizes: lockup ~110 px wide, symbol ~24 px.
- Don't recolour the track gradient, stretch the lockup, or place the navy mark
  on a dark background — use the white or dark variant instead.

As the Discord webhook avatar, point `avatar_url` at the raw icon:

```
https://raw.githubusercontent.com/Hadafsolutions/8orders-Meta-ads-Discord-bot/main/assets/brand/hadaf-track-icon-512.png
```

## Regenerating

```bash
pip install fonttools uharfbuzz brotli playwright
python tools/build_brand_assets.py
```

The script fetches the two fonts from Google Fonts (subset to the glyphs used),
outlines the text, writes the SVGs, and rasterises the PNGs with headless
Chromium. Edit the palette or geometry constants at the top of the script to
adjust the mark.
