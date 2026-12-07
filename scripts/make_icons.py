"""Render PNG icons and the social preview image from the brand SVGs (needs Playwright + Chromium).

Run after `python scripts/build.py` (the og-image reuses the home-page map). Outputs are committed.
"""
import asyncio
import base64
import re
from pathlib import Path

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "src" / "assets" / "brand"
FONTS = ROOT / "src" / "assets" / "fonts"


def font_url(name: str) -> str:
    return "data:font/woff2;base64," + base64.b64encode((FONTS / name).read_bytes()).decode()


def inline(name: str, style: str) -> str:
    return (BRAND / name).read_text().replace("<svg ", f'<svg style="{style}" ', 1)


def og_html() -> str:
    home = (ROOT / "site" / "index.html").read_text()
    svg = re.search(r'<svg viewBox="-10 -10.*?</svg>', home, re.S).group(0)
    svg = re.sub(r'<g class="map-meta".*?</g>', "", svg, flags=re.S)
    return f"""<html><head><style>
@font-face{{font-family:F;src:url({font_url("fraunces-latin-full-italic.woff2")})}}
@font-face{{font-family:S;src:url({font_url("source-sans-3-latin-600-normal.woff2")})}}
body{{margin:0;width:1200px;height:630px;background:#F6F2EA;display:grid;grid-template-columns:470px 1fr;align-items:center;overflow:hidden;
 --ink:#0F2D36;--ink-2:#465C63;--ink-3:#6A7D82;--paper:#F6F2EA;--land:#EEE6D4;--grid:#E3DBCC;--accent:#0B6F6A;--ochre:#C99331}}
.l{{padding:0 0 0 70px}} .k{{font:600 15px S;letter-spacing:.16em;color:#0B6F6A;margin-top:28px;text-transform:uppercase;line-height:1.5}}
.r svg{{width:700px;height:auto;margin-left:-10px}}
.graticule line{{stroke:var(--grid);stroke-dasharray:2 6}}
.ring{{fill:none;stroke:var(--ink-3);stroke-width:1.2;stroke-opacity:calc(.35 + var(--i) * .1)}}
.ring.coast{{fill:var(--land);stroke:var(--ink-2);stroke-opacity:.7}} .ring.l5,.ring.l6{{stroke:var(--accent)}}
.station .dot{{fill:var(--ochre);stroke:var(--paper);stroke-width:2.5}} .station .halo{{display:none}}
.station text{{font:italic 26px F;fill:var(--ink);paint-order:stroke;stroke:var(--paper);stroke-width:5px}}
</style></head><body><div class="l">{inline('wordmark.svg', 'width:360px;height:auto')}
<div class="k">Statistics · machine learning<br>environment, health &amp; the sea<br>University of Palermo</div></div><div class="r">{svg}</div></body></html>"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, size, out in (("favicon.svg", 32, "favicon-32.png"), ("symbol.svg", 512, "icon-512.png"),
                                ("symbol-square.svg", 180, "apple-touch-icon.png"), ("symbol.svg", 192, "icon-192.png")):
            pg = await b.new_page(viewport={"width": size, "height": size})
            await pg.set_content(f'<body style="margin:0">{inline(name, f"width:{size}px;height:{size}px;display:block")}</body>')
            await pg.screenshot(path=str(BRAND / out), omit_background=True)
        pg = await b.new_page(viewport={"width": 1200, "height": 630})
        await pg.set_content(og_html())
        await pg.evaluate('document.fonts.ready')
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=str(BRAND / "og-image.png"))
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
