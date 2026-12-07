# Da verificare con Giovanna prima della pubblicazione
Il CV non era allegato: questi punti sono ricostruiti da fonti pubbliche. Le voci segnate **(bozza)** hanno `draft: true` e non compaiono nella build di produzione finché non si toglie il flag.

## Percorso (`data/roles.yml`)
1. **Anno di inizio a UniPa:** messo **2022** (dal verbale del CdS in Biologia Marina: titolare di "Statistica applicata ai sistemi ecologici" dall'a.a. 2022/23). Confermare, e indicare se distinguere RTD-A / RTD-B (nelle slide ASviS di maggio 2025 risulta RTD-B).
2. **Titolo in inglese:** "Assistant Professor of Statistics (STAT-01/B)", come nella bio UniPa.

## Progetti (`data/projects.yml`)
3. **WIMBY** (Horizon Europe, GA 101083460): periodo 2023–2025 e ruolo "gruppo di ricerca, unità UniPa". Confermare date e ruolo.
4. **BREATHE** (PRIN 2022, 2022EC49YC): inserita come partecipante perché è prima autrice della revisione su *AI Review*; confermare unità e ruolo.
5. **CLIMACTIONS** (bozza): coautrice del caso di studio di Palermo (*E&P* 2025); va tenuto?
6. **Possibili progetti non inseriti** (ci sono articoli collegati, ma nessuna fonte sulla sua partecipazione): NBFC — National Biodiversity Future Center (Spoke 1), TURTLEBACK (tartarughe marine), TROPHYC (granchio blu), RETURN (rischi multipli / Stromboli). Indicare quali aggiungere, con ruolo e periodo.

## Didattica (`data/teaching.yml`)
7. Anni accademici (messo 2025/26 per i corsi senza data), nome esatto del corso di laurea LM-60, CFU/ore, lingua del laboratorio R di dottorato (messo EN). Le descrizioni dei corsi sono vuote: aggiungerle se si vuole.

## Interventi e novità
8. **SIS 2025, Genova** (bozza): confermare che l'intervento sia stato tenuto da lei.
9. **Nomina CSTE** (bozza): data della nomina (messo settembre 2025).
10. Altri congressi, seminari, premi o incarichi (revisioni, commissioni, società scientifiche) da aggiungere.

## Pubblicazioni
11. OpenAlex le attribuisce alcuni lavori clinici (es. chirurgia dei GIST, neurologia dell'invecchiamento): sono suoi? Ho già escluso un articolo di un'omonima sulla corrosione del calcestruzzo. Per nascondere una voce: DOI in `hide:` in `publications.overrides.yml`.
12. Le 7 pubblicazioni in evidenza in home sono una mia proposta (`selected:`).

## Testi e materiali
13. Bio e frase d'apertura (tagline): scritte da me a partire dalla bio UniPa e dalle pubblicazioni recenti.
14. **CV in PDF:** metterlo in `static/files/` e indicarne il percorso in `cv:` dentro `profile.yml` (la pagina CV mostrerà il pulsante di download).
15. Dominio definitivo (es. giovannacilluffo.rbind.io, come il tuo) e account GitHub/Netlify su cui pubblicarlo.
