# Giovanna Cilluffo — personal website

**🌐 [giovannacilluffo.netlify.app](https://giovannacilluffo.netlify.app)**

Bilingual (EN/IT) academic website of Giovanna Cilluffo, Assistant Professor of Statistics at the Department of Earth and Marine Sciences (DiSTeM), University of Palermo — statistical and machine learning for marine ecology, environment and respiratory health.

`academic-website` · `statistics` · `machine-learning` · `marine-ecology` · `environmental-health` · `static-site` · `python` · `jinja2` · `netlify`

## How it works
Static site generated with Python + Jinja2 from the YAML files in `data/`. Publications are refreshed every Monday from OpenAlex (via ORCID) by GitHub Actions; Netlify rebuilds the site on every push.

## Updating content
Edit only the files in `data/` (field reference in `data/schema.md`):

| File | Content |
|---|---|
| `profile.yml` | bio, role, links, contacts, research themes |
| `news.yml` | news on the home page |
| `projects.yml` | projects (`featured: true` to highlight) |
| `teaching.yml` | courses |
| `roles.yml` | career, honours, service, education |
| `talks.yml` | talks and posters |
| `publications.overrides.yml` | hide, highlight or add publications |

Entries with `draft: true` are not published.

## Local build
```bash
pip install -r requirements.txt
python scripts/build.py          # → site/
python -m http.server -d site 8000
```
