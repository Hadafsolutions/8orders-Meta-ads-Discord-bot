"""
Generates the Hadaf Track brand assets (SVG + PNG) into assets/brand/.

Text is converted to outlines, so the SVGs render identically everywhere
without shipping or installing the fonts.

Requires: fonttools, uharfbuzz, brotli (pip install fonttools uharfbuzz brotli)
PNG rendering uses headless Chromium (optional; set CHROME env var to override).
"""

import math
import os
import re
import subprocess
import urllib.request
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "brand"
CACHE = Path(os.environ.get("BRAND_FONT_CACHE", "/tmp/hadaf-brand-fonts"))

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

# ── brand palette ────────────────────────────────────────────────────────────
INK = "#0B2239"       # deep navy — primary
INK_SOFT = "#5C7086"  # secondary text
ACCENT_A = "#2BD9A8"  # track gradient start
ACCENT_B = "#0AA5C4"  # track gradient end
PAPER = "#FFFFFF"

LATIN = "HADAFTRCKMETSPORINGYVWU ·"
ARABIC = "هدف تراك"

FONTS = {
    "manrope-800": ("Manrope:wght@800", LATIN),
    "manrope-500": ("Manrope:wght@500", LATIN),
    "tajawal-700": ("Tajawal:wght@700", ARABIC),
}


def font_path(key: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    ttf = CACHE / f"{key}.ttf"
    if ttf.exists():
        return ttf
    family, text = FONTS[key]
    css_url = (
        "https://fonts.googleapis.com/css2?family="
        + urllib.parse.quote(family, safe=":@;")
        + "&text="
        + urllib.parse.quote(text)
    )
    req = urllib.request.Request(css_url, headers={"User-Agent": UA})
    css = urllib.request.urlopen(req, timeout=30).read().decode()
    url = re.search(r"https://fonts\.gstatic\.com[^)]*", css).group(0)
    woff2 = CACHE / f"{key}.woff2"
    woff2.write_bytes(urllib.request.urlopen(url, timeout=30).read())
    font = TTFont(woff2)
    font.flavor = None
    font.save(ttf)
    return ttf


def text_outline(key: str, text: str, size: float, tracking: float = 0.0, rtl: bool = False):
    """Return (svg path data, advance width) for `text` set at `size` px on baseline y=0."""
    path = font_path(key)
    blob = hb.Blob.from_file_path(str(path))
    face = hb.Face(blob)
    hbfont = hb.Font(face)
    upem = face.upem
    hbfont.scale = (upem, upem)

    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    if rtl:
        buf.direction = "rtl"
    hb.shape(hbfont, buf)

    tt = TTFont(path)
    glyphset = tt.getGlyphSet()
    order = tt.getGlyphOrder()
    scale = size / upem
    track_px = tracking * size

    x = 0.0
    chunks = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(glyphset, ntos=lambda v: f"{v:.2f}")
        tpen = TransformPen(
            pen,
            Transform(scale, 0, 0, -scale, x + pos.x_offset * scale, -pos.y_offset * scale),
        )
        glyphset[order[info.codepoint]].draw(tpen)
        d = pen.getCommands()
        if d:
            chunks.append(d)
        x += pos.x_advance * scale + track_px
    return " ".join(chunks), max(0.0, x - track_px)


def cap_height(key: str) -> float:
    tt = TTFont(font_path(key))
    os2 = tt["OS/2"]
    cap = getattr(os2, "sCapHeight", 0) or int(tt["head"].unitsPerEm * 0.7)
    return cap / tt["head"].unitsPerEm


# ── the mark ─────────────────────────────────────────────────────────────────
# A target (هدف) with a growth track curving into the bullseye. The rings are
# cut away around the track so the two forms read as one movement rather than a
# tangle of strokes — the clearance is part of the artwork, not a background.
MARK_VIEWBOX = 100
CX, CY = 50.0, 50.0
R_OUT, R_IN = 33.0, 17.5
STROKE = 9.0
DOT_R = 8.0
CLEARANCE = 5.0
TRACK = f"M 8 92 C 24 88 32 76 {CX:g} {CY:g}"


def mark(ink: str, grad_id: str) -> str:
    cut = f"cut-{grad_id}"
    return f"""  <mask id="{cut}" maskUnits="userSpaceOnUse" x="-6" y="-6" width="112" height="112">
    <rect x="-6" y="-6" width="112" height="112" fill="#fff"/>
    <path d="{TRACK}" fill="none" stroke="#000" stroke-width="{STROKE + CLEARANCE * 2:g}" stroke-linecap="round" stroke-linejoin="round"/>
    <circle cx="{CX:g}" cy="{CY:g}" r="{DOT_R + CLEARANCE:g}" fill="#000"/>
  </mask>
  <g mask="url(#{cut})" fill="none" stroke="{ink}" stroke-width="{STROKE:g}">
    <circle cx="{CX:g}" cy="{CY:g}" r="{R_OUT:g}"/>
    <circle cx="{CX:g}" cy="{CY:g}" r="{R_IN:g}"/>
  </g>
  <path d="{TRACK}" fill="none" stroke="url(#{grad_id})" stroke-width="{STROKE:g}" stroke-linecap="round"/>
  <circle cx="{CX:g}" cy="{CY:g}" r="{DOT_R:g}" fill="url(#{grad_id})"/>"""


def gradient(grad_id: str) -> str:
    return (
        f'  <linearGradient id="{grad_id}" x1="8" y1="92" x2="56" y2="44" '
        f'gradientUnits="userSpaceOnUse">\n'
        f'    <stop offset="0" stop-color="{ACCENT_A}"/>\n'
        f'    <stop offset="1" stop-color="{ACCENT_B}"/>\n'
        f"  </linearGradient>"
    )


def svg_header(w: float, h: float, title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" '
        f'viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="{title}">\n'
        f"  <title>{title}</title>\n"
    )


def write(name: str, body: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    p.write_text(body)
    print(f"  wrote {p.relative_to(ROOT)}")
    return p


# ── lockups ──────────────────────────────────────────────────────────────────
MARK_SIZE = 88.0
GAP = 26.0
PAD = 12.0


def build_mark(name: str, ink: str):
    size = 120
    s = MARK_SIZE / MARK_VIEWBOX
    body = svg_header(size, size, "Hadaf Track")
    body += "  <defs>\n" + gradient("g") + "\n  </defs>\n"
    inner = mark(ink, "g")
    off = (size - MARK_SIZE) / 2
    body += f'  <g transform="translate({off:.2f} {off:.2f}) scale({s:.5f})">\n{inner}\n  </g>\n</svg>\n'
    write(name, body)


def build_lockup(name: str, ink: str, sub_ink: str, arabic: bool = False, bg: str = None):
    cap = 46.0  # cap height of the wordmark, px
    size_bold = cap / cap_height("manrope-800")
    size_med = cap / cap_height("manrope-500")

    d_hadaf, w_hadaf = text_outline("manrope-800", "HADAF", size_bold, tracking=0.02)
    space = size_med * 0.30
    d_track, w_track = text_outline("manrope-500", "TRACK", size_med, tracking=0.16)

    rows = [(d_hadaf, 0.0, ink), (d_track, w_hadaf + space, sub_ink)]
    word_w = w_hadaf + space + w_track

    ar_d = ar_w = None
    if arabic:
        ar_size = 34.0
        ar_d, ar_w = text_outline("tajawal-700", "هدف تراك", ar_size, rtl=True)

    text_h = cap + (26.0 + 34.0 * 0.78 if arabic else 0.0)
    height = max(MARK_SIZE, text_h) + PAD * 2
    width = PAD * 2 + MARK_SIZE + GAP + max(word_w, ar_w or 0)

    body = svg_header(width, height, "Hadaf Track")
    body += "  <defs>\n" + gradient("g") + "\n  </defs>\n"
    if bg:
        body += f'  <rect width="{width:.0f}" height="{height:.0f}" fill="{bg}"/>\n'

    s = MARK_SIZE / MARK_VIEWBOX
    mark_y = (height - MARK_SIZE) / 2
    body += f'  <g transform="translate({PAD:.2f} {mark_y:.2f}) scale({s:.5f})">\n{mark(ink, "g")}\n  </g>\n'

    text_x = PAD + MARK_SIZE + GAP
    baseline = (height - text_h) / 2 + cap
    body += f'  <g transform="translate({text_x:.2f} {baseline:.2f})">\n'
    for d, dx, color in rows:
        body += f'    <path d="{d}" fill="{color}" transform="translate({dx:.2f} 0)"/>\n'
    if ar_d:
        body += f'    <path d="{ar_d}" fill="{sub_ink}" transform="translate(0 {26.0 + 34.0 * 0.78:.2f})" opacity="0.9"/>\n'
    body += "  </g>\n</svg>\n"
    write(name, body)


def build_app_icon(name: str, size: int = 512):
    radius = size * 0.22
    m = size * 0.20
    inner = size - m * 2
    s = inner / MARK_VIEWBOX
    body = svg_header(size, size, "Hadaf Track")
    body += "  <defs>\n" + gradient("g") + "\n"
    body += (
        f'    <linearGradient id="bg" x1="0" y1="0" x2="{size}" y2="{size}" '
        f'gradientUnits="userSpaceOnUse">\n'
        f'      <stop offset="0" stop-color="#12304F"/>\n'
        f'      <stop offset="1" stop-color="{INK}"/>\n'
        f"    </linearGradient>\n  </defs>\n"
    )
    body += f'  <rect width="{size}" height="{size}" rx="{radius:.0f}" fill="url(#bg)"/>\n'
    body += f'  <g transform="translate({m:.2f} {m:.2f}) scale({s:.5f})">\n{mark(PAPER, "g")}\n  </g>\n</svg>\n'
    write(name, body)


# ── PNG rendering ────────────────────────────────────────────────────────────
CHROME_CANDIDATES = [
    os.environ.get("CHROME", ""),
    "/opt/pw-browsers/chromium-1194/chrome-linux/chrome",
    "/usr/bin/chromium",
    "/usr/bin/google-chrome",
]


def chrome() -> str | None:
    for c in CHROME_CANDIDATES:
        if c and Path(c).exists():
            return c
    return None


def render_png(svg: Path, png: Path, width: int, transparent: bool = True):
    """Rasterise an SVG at a given pixel width using headless Chromium."""
    exe = chrome()
    if not exe:
        print("  (skipping PNG: no Chromium found)")
        return
    src = svg.read_text()
    w, h = (float(re.search(rf'{a}="([\d.]+)"', src).group(1)) for a in ("width", "height"))
    height = round(h * (width / w))
    html = (
        "<!doctype html><meta charset='utf-8'>"
        "<style>html,body{margin:0;padding:0;border:0;overflow:hidden}"
        f"svg{{display:block;width:{width}px;height:{height}px}}</style>" + src
    )
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": width, "height": height})
        page.set_content(html)
        page.screenshot(path=str(png), omit_background=transparent)
        browser.close()
    print(f"  wrote {png.relative_to(ROOT)} ({width}x{height})")


def main():
    print("Building brand assets…")
    build_mark("hadaf-track-mark.svg", INK)
    build_mark("hadaf-track-mark-white.svg", PAPER)
    build_lockup("hadaf-track-logo.svg", INK, INK_SOFT)
    build_lockup("hadaf-track-logo-dark.svg", PAPER, "#A9BCCF")
    build_lockup("hadaf-track-logo-ar.svg", INK, INK_SOFT, arabic=True)
    build_lockup("hadaf-track-logo-ar-dark.svg", PAPER, "#A9BCCF", arabic=True)
    build_app_icon("hadaf-track-icon.svg")

    render_png(OUT / "hadaf-track-logo.svg", OUT / "hadaf-track-logo.png", 1600)
    render_png(OUT / "hadaf-track-logo-dark.svg", OUT / "hadaf-track-logo-dark.png", 1600)
    render_png(OUT / "hadaf-track-logo-ar.svg", OUT / "hadaf-track-logo-ar.png", 1600)
    render_png(OUT / "hadaf-track-logo-ar-dark.svg", OUT / "hadaf-track-logo-ar-dark.png", 1600)
    render_png(OUT / "hadaf-track-mark.svg", OUT / "hadaf-track-mark.png", 512)
    render_png(OUT / "hadaf-track-mark-white.svg", OUT / "hadaf-track-mark-white.png", 512)
    render_png(OUT / "hadaf-track-icon.svg", OUT / "hadaf-track-icon-512.png", 512, transparent=False)
    render_png(OUT / "hadaf-track-icon.svg", OUT / "hadaf-track-icon-1024.png", 1024, transparent=False)
    render_png(OUT / "hadaf-track-icon.svg", OUT / "hadaf-track-icon-256.png", 256, transparent=False)
    print("Done ✓")


if __name__ == "__main__":
    import urllib.parse  # noqa: E402  (used in font_path)
    main()
