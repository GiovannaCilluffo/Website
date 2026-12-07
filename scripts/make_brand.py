"""Generate the brand SVGs: wordmark ("giovanna / cilluffo") and the isoline symbol.

Wordmark: Fraunces (soft, optical-size display serif) outlined to paths, so the
logo does not depend on fonts being loaded. The thin underline is a density
curve; the symbol is a tiny contour map, the same motif as the home page.
Run once; outputs are committed. Needs fontTools + brotli and the npm package
@fontsource-variable/fraunces (or set FRAUNCES_DIR) — see README.
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from isolines import Bump, isolines, smooth_path  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "assets" / "brand"
FONTS = Path(os.environ.get("FRAUNCES_DIR", "/tmp/fonts/node_modules/@fontsource-variable/fraunces/files"))
INK, PAPER, ACCENT, ACCENT_DARK, OCHRE = "#0F2D36", "#F6F2EA", "#0B7A75", "#5CCFC4", "#D9A441"

_cache: dict = {}


def font(italic: bool, wght: int, opsz: int, soft: int = 100):
    key = (italic, wght, opsz, soft)
    if key not in _cache:
        f = TTFont(FONTS / f"fraunces-latin-full-{'italic' if italic else 'normal'}.woff2")
        _cache[key] = instantiateVariableFont(f, {"wght": wght, "opsz": opsz, "SOFT": soft, "WONK": 0})
    return _cache[key]


def text_path(f: TTFont, text: str, size: float, x: float, y: float, tracking: float = 0.0):
    gs, cmap = f.getGlyphSet(), f.getBestCmap()
    scale = size / f["head"].unitsPerEm
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    cursor = x
    for ch in text:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(pen, (scale, 0, 0, -scale, cursor, y)))
        cursor += gs[g].width * scale + tracking
    return pen.getCommands(), cursor - tracking


def wave(x0: float, x1: float, y: float, amp: float = 2.2) -> str:
    """A density-like curve: flat, a soft bump, flat again — drawn as the underline."""
    pts = []
    n = 60
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        t = (x - (x0 + 0.9 * (x1 - x0))) / ((x1 - x0) * 0.06)
        pts.append((x, y - amp * math.exp(-0.5 * t * t) * 2.4))
    return smooth_path(pts, closed=False, ndigits=2)


def wordmark(ink: str, accent: str) -> str:
    top, w1 = text_path(font(False, 520, 9, 50), "GIOVANNA", 12.5, 2, 15, tracking=3.4)
    main, w2 = text_path(font(True, 420, 72, 100), "cilluffo", 46, 0, 56)
    width = max(w1, w2) + 12
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} 76" role="img" aria-label="Giovanna Cilluffo">'
            f'<path fill="{ink}" d="{top}"/><path fill="{ink}" d="{main}"/>'
            f'<path d="{wave(1, width - 9, 69)}" fill="none" stroke="{accent}" stroke-width="1" stroke-linecap="round"/>'
            f'<circle cx="{1 + 0.9 * (width - 10):.1f}" cy="{69 - 2.2 * 2.4 - 3.4:.1f}" r="2.3" fill="{accent}"/></svg>')


SYMBOL_BUMPS = (Bump(44, 64, 15, 12, 1.0, -35), Bump(76, 40, 10, 9, 0.8, 20), Bump(62, 54, 14, 9, 0.35, -40), Bump(28, 86, 8, 6, 0.3, 0))


def symbol(bg: str, fg: str, dot: str, rounded: bool = True, levels=(0.1, 0.32, 0.55, 0.8), stroke: float = 3) -> str:
    rings = isolines(SYMBOL_BUMPS, 112, 112, levels, step=2.0)
    paths = ""
    for r in rings:
        op = 0.55 + 0.45 * r["level"] / (len(levels) - 1)
        paths += f'<path d="{smooth_path(r["points"])}" fill="none" stroke="{fg}" stroke-opacity="{op:.2f}" stroke-width="{stroke}"/>'
    rx = 24 if rounded else 0
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 112 112" role="img" aria-label="Giovanna Cilluffo">'
            f'<rect width="112" height="112" rx="{rx}" fill="{bg}"/>{paths}'
            f'<circle cx="44" cy="64" r="5" fill="{dot}"/></svg>')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "wordmark.svg").write_text(wordmark(INK, ACCENT))
    (OUT / "wordmark-dark.svg").write_text(wordmark(PAPER, ACCENT_DARK))
    (ROOT / "src" / "templates" / "partials" / "wordmark.svg").write_text(wordmark("currentColor", "var(--accent)"))
    (OUT / "symbol.svg").write_text(symbol(INK, PAPER, OCHRE))
    (OUT / "favicon.svg").write_text(symbol(INK, PAPER, OCHRE, levels=(0.12, 0.45, 0.8), stroke=5.5))
    (OUT / "symbol-square.svg").write_text(symbol(INK, PAPER, OCHRE, rounded=False))


if __name__ == "__main__":
    main()
