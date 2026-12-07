"""Build the static site: data/*.yml + templates -> site/ (EN at /, IT at /it/)."""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path


import math
import os

import yaml

import data  # noqa: E402
from isolines import Bump, isolines, point_in_ring, smooth_path  # noqa: E402
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape

ROOT = Path(__file__).resolve().parents[1]
LANGS = ("en", "it")
DEFAULT_LANG = "en"
BASE_URL = os.environ.get("SITE_URL", "https://giovannacilluffo.netlify.app").rstrip("/")
PAGES = ("index", "publications", "teaching", "projects", "talks", "cv")


SAFE_SCHEMES = ("http://", "https://", "mailto:", "/")


def safe_url(url) -> str:
    url = (url or "").strip()
    return url if url.startswith(SAFE_SCHEMES) and not url.startswith("//") else ""


_CODE = re.compile(r"\([^()]{1,24}\)|\b[A-Z0-9]+(?:[-/][A-Z0-9]+)+\b")


def keep_codes(text) -> Markup:
    """Escape text and keep codes such as (STAT-01/A), RTD-B or 13/STAT-01 on one line."""
    out, last = [], 0
    text = str(text or "")
    for m in _CODE.finditer(text):
        out.append(escape(text[last:m.start()]))
        out.append(Markup('<span class="nowrap">') + escape(m.group(0)) + Markup("</span>"))
        last = m.end()
    out.append(escape(text[last:]))
    return Markup("").join(out)


def url_for(page: str, lang: str) -> str:
    prefix = "/" if lang == DEFAULT_LANG else f"/{lang}/"
    return prefix if page == "index" else f"{prefix}{page}/"


def _env() -> Environment:
    env = Environment(
        loader=FileSystemLoader(ROOT / "src" / "templates"),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals["url_for"] = url_for
    env.globals["LANGS"] = LANGS
    env.globals["BASE_URL"] = BASE_URL
    env.filters["safe_url"] = safe_url
    env.filters["keep_codes"] = keep_codes
    return env


def _out_path(out_dir: Path, page: str, lang: str) -> Path:
    rel = url_for(page, lang).strip("/")
    return out_dir / rel / "index.html" if rel else out_dir / "index.html"


def render_pages(env: Environment, context: dict, out_dir: Path, pages=PAGES) -> list[Path]:
    written = []
    for lang in LANGS:
        for page in pages:
            tpl = env.get_template(f"{page}.html")
            t = context.get("strings", {}).get(lang, {})
            html = tpl.render(lang=lang, page=page, t=t, **context)
            path = _out_path(out_dir, page, lang)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(html, encoding="utf-8")
            written.append(path)
    return written


def copy_static(out_dir: Path) -> None:
    for src in (ROOT / "static", ROOT / "src" / "assets"):
        if src.exists():
            shutil.copytree(src, out_dir if src.name == "static" else out_dir / "assets", dirs_exist_ok=True)


def build(data_dir: Path, out_dir: Path) -> list[Path]:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    context = load_context(data_dir)
    written = render_pages(_env(), context, out_dir)
    copy_static(out_dir)
    return written


class ValidationError(Exception):
    pass


HERO_W, HERO_H = 840, 480
# section -> (x, y, spread x, spread y, rotation): a fixed "island" whose peaks are the parts of the site
HERO_LAYOUT = {
    "publications": (300, 228, 92, 66, -22),
    "projects": (565, 150, 70, 50, 28),
    "teaching": (612, 338, 60, 44, -12),
    "career": (168, 352, 56, 40, 32),
    "talks": (418, 392, 48, 32, 0),
    "contact": (735, 236, 40, 30, 0),
}
# unlabelled seamounts: they make the relief look natural
HERO_EXTRA = (Bump(118, 132, 34, 24, 0.28, 20), Bump(470, 88, 28, 20, 0.22, 0), Bump(770, 410, 30, 20, 0.24, 0),
              Bump(440, 260, 60, 40, 0.18, 10))
HERO_LEVELS = (0.07, 0.16, 0.27, 0.4, 0.55, 0.71, 0.87)


def hero_map(sizes: dict) -> dict:
    """Isolines of a density whose peaks are the site's sections (height ~ amount of content)."""
    present = [s for s in HERO_LAYOUT if sizes.get(s)]
    biggest = max([sizes[s] for s in present] or [1])
    bumps, peaks = list(HERO_EXTRA), []
    for s in present:
        x, y, sx, sy, rot = HERO_LAYOUT[s]
        w = 0.78 + 0.22 * math.sqrt(sizes[s] / biggest)
        bumps.append(Bump(x, y, sx, sy, w, rot))
        peaks.append((s, x, y))
    rings = []
    for r in isolines(bumps, HERO_W, HERO_H, HERO_LEVELS, step=6.0):
        inside = [s for s, x, y in peaks if r["closed"] and point_in_ring((x, y), r["points"])]
        rings.append({"d": smooth_path(r["points"], r["closed"]), "level": r["level"],
                      "section": inside[0] if len(inside) == 1 else "", "coast": r["level"] == 0})
    rings.sort(key=lambda r: r["level"])
    stations = [{"section": s, "x": x, "y": y, "left": x > HERO_W - 150} for s, x, y in peaks]
    return {"rings": rings, "stations": stations, "w": HERO_W, "h": HERO_H, "levels": len(HERO_LEVELS)}


def _strings(lang: str) -> dict:
    return yaml.safe_load((ROOT / "src" / "i18n" / f"{lang}.yml").read_text(encoding="utf-8"))


def _production() -> bool:
    return os.environ.get("BUILD_ENV") == "production"


def load_context(data_dir: Path) -> dict:
    site = data.load_all(data_dir)
    errors = data.validate(site)
    if errors:
        raise ValidationError("\n".join(errors))
    pending = data.drafts(site)
    if pending:
        print(f"WARNING: {len(pending)} draft item(s) awaiting approval:", file=sys.stderr)
        for item in pending:
            print(f"  - {item}", file=sys.stderr)
    if _production() and site.profile.get("draft"):
        raise ValidationError("profile.yml is still a draft: approve it (remove 'draft: true') before a production build")
    if _production():
        for name in data.LIST_FILES:
            setattr(site, name, [i for i in getattr(site, name) if not i.get("draft")])
    meta = {k: v for k, v in site.software_meta.items()}
    counts = {
        "pubs": len(site.publications),
        "articles": sum(1 for p in site.publications if p.get("type") == "article"),
        "cites": sum(p.get("citations") or 0 for p in site.publications),
        "projects": sum(1 for p in site.projects if p.get("kind") in ("funded", "research")),
        "courses": sum(1 for c in site.teaching if c.get("current") and c.get("level") != "open"),
    }
    present = {
        "publications": bool(site.publications), "software": bool(site.software), "teaching": bool(site.teaching),
        "projects": bool(site.projects), "career": bool(site.roles), "talks": bool(site.talks), "contact": True,
        "news": bool(site.news),
    }
    hero = hero_map({"publications": len(site.publications), "projects": len(site.projects),
                     "teaching": len(site.teaching), "career": len(site.roles), "talks": len(site.talks), "contact": 3})
    import datetime as _dt
    return {"site": site, "tr": data.tr, "drafts": pending, "hero": hero, "counts": counts, "present": present,
            "build_date": _dt.date.today(),
            "software_meta": meta, "strings": {l: _strings(l) for l in LANGS}}


def main(argv: list[str]) -> int:
    out = ROOT / "site"
    try:
        files = build(ROOT / "data", out)
    except ValidationError as exc:
        print(f"Data validation failed:\n{exc}", file=sys.stderr)
        return 1
    print(f"Built {len(files)} pages into {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
