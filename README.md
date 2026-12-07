# Giovanna Cilluffo — sito personale

Sito accademico statico e bilingue (EN in `/`, IT in `/it/`) di Giovanna Cilluffo, Statistica al DiSTeM dell'Università di Palermo.
Stesso motore del sito di Gianluca Sottile (Python + Jinja2 + YAML, nessun framework JS), con identità visiva propria.

## Identità visiva
- **Motivo:** una mappa a isolinee — la densità kernel del suo lavoro. Ogni vetta è una sezione del sito (pubblicazioni, progetti, didattica…), alta in proporzione ai contenuti; passando sopra a una "stazione" si accendono le sue isolinee. Richiama i modelli di nicchia, il GIS e le scienze della Terra e del Mare.
- **Logo:** firma "GIOVANNA / *cilluffo*" in Fraunces corsivo con una sottile curva di densità; simbolo = isola a isolinee con una stazione color zolfo (favicon, icone, anteprima social).
- **Palette "mare e sabbia":** inchiostro abissale `#0F2D36`, sabbia `#F6F2EA`, verde mare `#0B6F6A`, ocra zolfo `#C99331`; tema scuro automatico.
- **Caratteri:** Fraunces (titoli) e Source Sans 3 (testo), inclusi nel sito (licenza OFL, `src/assets/fonts/LICENSE-fonts.txt`).

## Build locale
```bash
pip install -r requirements.txt -r requirements-dev.txt
python scripts/build.py      # genera site/
python -m pytest             # test
python -m http.server -d site 8000
```
In produzione (`BUILD_ENV=production`) le voci con `draft: true` non vengono pubblicate. L'indirizzo canonico si imposta con `SITE_URL` (default `https://giovannacilluffo.netlify.app`).

## Cosa si modifica a mano
Solo i file in `data/` (vedi `data/schema.md`): `profile.yml`, `news.yml`, `projects.yml`, `teaching.yml`, `roles.yml`, `talks.yml`, `publications.overrides.yml`.
Le pubblicazioni (`data/publications.json`) si aggiornano da sole ogni lunedì da OpenAlex tramite l'ORCID scritto in `profile.yml` (GitHub Actions → `refresh.yml`).
La prima versione è stata generata dal seme `data/seed/openalex-2026-12-07.tsv` con `python scripts/fetch_publications.py --from-tsv data/seed/openalex-2026-12-07.tsv`.

## Rigenerare logo e icone (solo se cambiano)
```bash
npm i @fontsource-variable/fraunces          # sorgente dei font per il logo
FRAUNCES_DIR=node_modules/@fontsource-variable/fraunces/files python scripts/make_brand.py
python scripts/build.py && python scripts/make_icons.py   # PNG + og-image (richiede Playwright)
```

## Pubblicazione (Netlify, come il sito di Gianluca)
1. Creare un repository GitHub (es. `giovanna-cilluffo/personal-website`) e caricarci questa cartella.
2. Su Netlify: *Add new site → Import from Git*, scegliere il repository; `netlify.toml` contiene già comando di build e cartella `site`.
3. Impostare la variabile `SITE_URL` con il dominio definitivo (es. `https://giovannacilluffo.rbind.io`).
4. Su GitHub abilitare le Actions; facoltativo: variabile `OPENALEX_MAILTO` con un'email per il "polite pool" di OpenAlex.
