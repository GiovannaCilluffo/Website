from pathlib import Path
from conftest import FIXTURES
import build


def test_build_writes_both_languages(tmp_path):
    out = tmp_path / "site"
    build.build(FIXTURES / "data", out)
    en = (out / "index.html").read_text()
    it = (out / "it" / "index.html").read_text()
    for html in (en, it):
        assert 'hreflang="it"' in html
        assert 'hreflang="en"' in html
        assert 'hreflang="x-default"' in html
    assert '<html lang="en"' in en
    assert '<html lang="it"' in it


def test_url_for():
    assert build.url_for("publications", "it") == "/it/publications/"
    assert build.url_for("index", "en") == "/"
    assert build.url_for("index", "it") == "/it/"


def test_build_fails_on_invalid_data(tmp_path):
    import shutil, pytest
    dd = tmp_path / "data"
    shutil.copytree(FIXTURES / "data", dd)
    (dd / "news.yml").write_text("- {id: x, text: no date}\n")
    with pytest.raises(build.ValidationError):
        build.build(dd, tmp_path / "site")


def _build_real(tmp_path, env=None, monkeypatch=None):
    out = tmp_path / "site"
    build.build(build.ROOT / "data", out)
    return out


def test_empty_section_hidden(tmp_path):
    import shutil
    dd = tmp_path / "data"
    shutil.copytree(FIXTURES / "data", dd)
    (dd / "news.yml").write_text("")
    out = tmp_path / "site"
    build.build(dd, out)
    html = (out / "index.html").read_text()
    assert 'id="news"' not in html and 'id="projects"' not in html


def test_counters_match_data(tmp_path):
    import json, re
    out = _build_real(tmp_path)
    html = (out / "index.html").read_text()
    pubs = json.loads((build.ROOT / "data" / "publications.json").read_text())["items"]
    assert re.search(r'data-count="pubs">%d<' % len(pubs), html)
    assert 'data-value="%d"' % sum(p.get("citations") or 0 for p in pubs) in html


def test_no_draft_in_production(tmp_path, monkeypatch, capsys):
    import shutil
    monkeypatch.setenv("BUILD_ENV", "production")
    dd = tmp_path / "data"
    shutil.copytree(build.ROOT / "data", dd)
    proj = (dd / "projects.yml").read_text().replace("- id: breathe\n", "- id: breathe\n  draft: true\n")
    (dd / "projects.yml").write_text(proj)
    out = tmp_path / "site"
    build.build(dd, out)
    html = (out / "index.html").read_text()
    assert "Big data, IoT and AI" not in html  # draft project hidden
    assert "WIMBY" in html                # approved project shown
    assert "draft item" in capsys.readouterr().err


def test_no_external_runtime_fetch():
    js = (build.ROOT / "src" / "assets" / "js" / "site.js").read_text()
    assert "fetch(" not in js and "XMLHttpRequest" not in js


def test_hero_map_every_section_has_its_own_peak():
    sizes = {s: 5 for s in build.HERO_LAYOUT}
    hero = build.hero_map(sizes)
    assert [s["section"] for s in hero["stations"]] == list(build.HERO_LAYOUT)
    tagged = {r["section"] for r in hero["rings"] if r["section"]}
    assert tagged == set(build.HERO_LAYOUT)          # hovering any station highlights some rings
    assert sum(r["coast"] for r in hero["rings"]) >= 1
    assert all(r["d"].endswith("Z") for r in hero["rings"])  # zero border: every isoline is closed


def test_hero_map_skips_empty_sections():
    hero = build.hero_map({"publications": 10, "contact": 3})
    assert [s["section"] for s in hero["stations"]] == ["publications", "contact"]


def test_isolines_ring_contains_its_peak():
    from isolines import Bump, isolines, point_in_ring
    rings = isolines([Bump(50, 50, 10, 10)], 100, 100, (0.5,), step=2)
    assert len(rings) == 1 and rings[0]["closed"]
    assert point_in_ring((50, 50), rings[0]["points"]) and not point_in_ring((5, 5), rings[0]["points"])


def test_keep_codes_prevents_breaking_inside_codes():
    out = str(build.keep_codes("Associate Professor of Statistics (STAT-01/A)"))
    assert out == 'Associate Professor of Statistics <span class="nowrap">(STAT-01/A)</span>'
    assert '<span class="nowrap">RTD-B</span>' in str(build.keep_codes("Assistant Professor RTD-B"))
    assert "&lt;b&gt;" in str(build.keep_codes("<b>x</b>"))
