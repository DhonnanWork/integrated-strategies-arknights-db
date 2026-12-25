# Arknights IS2 — 傀影与猩红孤钻 / Phantom & Crimson Solitaire database (scrape workspace)

Offline, structured scrape of Arknights Integrated Strategies #2 from PRTS Wiki (Chinese), archived 2026-12-26.

## Quick map

| Need | Open |
|---|---|
| Summary / counts / caveats | `REPORT.md` |
| Overview, rules, difficulty, squads, regions, mechanics | `docs/01_overview_mechanics.md` |
| All 4 endings + unlock routes | `docs/02_endings.md` |
| All 45 events with options/outcomes | `docs/03_events.md` |
| All 245 collectibles | `docs/04_collectibles.md` |
| All 54 stages with enemies/emergency intel | `docs/05_stages.md` |
| Plays, tactical items, hallucinations, deep investigation, monthly squads, Castle Notes, Backstage, illustrations | `docs/06_theme_systems.md` |
| Counts, quick enemy sheet, mappings, file index | `docs/07_quick_reference.md` |
| Structured data | `data/json/*.json` |
| Spreadsheet exports | `data/csv/*.csv` |
| Archived PRTS wikitext/HTML | `raw/` |
| Icons, maps, CGs, illustrations + manifest | `assets/images/` |

## Counts

- 45 events (201 options, 122 outcome scenes)
- 245 collectibles (238 sequential + 7 PCS)
- 54 stages (36 ISW-NO + 9 ISW-DF + 4 ISW-DU + 5 ISW-SP; 36 emergency variants; 398 enemy rows)
- 4 endings, 10 squads, 26 plays, 6 tactical items, 13+7 hallucinations, 12 deep investigation cases, 8 monthly squads, 155 Castle Notes levels, 45 Backstage nodes, 41 illustrations
- 392 images downloaded (manifest: `assets/images/manifest.json`)
- Validation: 79 checks, ALL PASS (`raw/_validation.txt`)

## Rebuild

```bash
cd /tmp/opencode/is2-scrape
python3 scripts/fetch_wiki.py "傀影与猩红孤钻" ...   # cached; --force to refetch
python3 scripts/build_data.py
python3 scripts/export_csv.py
python3 scripts/fetch_images.py
python3 scripts/render_docs.py
python3 scripts/validate.py
```
