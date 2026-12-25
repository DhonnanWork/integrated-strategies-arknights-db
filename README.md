# Integrated Strategies Arknights DB

Offline database / reference for **Arknights Integrated Strategies** (currently IS7 complete; IS2–IS6 being added). Fan-made reference; Arknights assets and text belong to Hypergryph / Yostar.

Everything here is offline-queryable. Primary source: PRTS Wiki (Chinese), archived in `sources/`. Fan-made reference; Arknights assets and text belong to Hypergryph / Yostar.

## Where to find things

| Need | Open |
|---|---|
| Overview + folder map | `docs/01_overview.md` |
| Core rules, difficulty, squads, starting conditions | `docs/02_mechanics.md` |
| Floors/regions + all 4 endings and unlock routes | `docs/03_regions_and_endings.md` |
| Every map node type | `docs/04_node_types.md` |
| All 41 events, options and outcomes | `docs/05_events.md` |
| All 251 collectibles | `docs/06_collectibles.md` |
| All 44 parts (加工品/自然物/概念体) | `docs/07_parts.md` |
| All 77 stages with enemy lists / emergency intel | `docs/08_stages.md` |
| Mechanist, emergency hire, shops | `docs/09_operators_merchants.md` |
| Monthly commissions, Source Stack, Life Game tech tree | `docs/10_meta_progression.md` |
| Lore database index | `docs/11_lore_database.md` |
| Sources / rebuild instructions | `docs/12_sources.md` |
| Quick answers to earlier questions | `docs/13_quick_answers.md` |
| **Browse images visually (searchable gallery)** | `docs/gallery.html` — open in a browser |

Machine-readable:

- `data/is7.db` — SQLite (tables: `meta`, `events`, `event_options`, `collectibles`, `parts`, `stages`, `stage_enemies`, `endings`)
- `data/json/*.json` — full structured data
- `data/csv/*.csv` — spreadsheet-friendly exports
- `sources/prts_wikitext/` — archived PRTS wikitext
- `sources/prts_rendered_text/` — full rendered PRTS text dumps
- `assets/images/` — locally downloaded collectible icons, part icons, stage map previews, ending CGs, plus `manifest.json`
- `docs/gallery.html` — searchable/filterable visual gallery of all 251 collectibles, 44 parts, 77 stage maps and 4 ending CGs
- Image metadata is stored in SQLite/JSON/CSV: `image_path`, `image_url`, plus the `images` table

## Quick queries

```bash
cd "Arknights IS7"   # repo root
python3 _tools/query.py search 沙盘
python3 _tools/query.py event 线人
python3 _tools/query.py event 未涉足之树
python3 _tools/query.py collectible 怦然信标
python3 _tools/query.py part 小八界
python3 _tools/query.py stage 猎犬病原
python3 _tools/query.py endings
python3 _tools/query.py sql "SELECT name,effect FROM collectibles WHERE rarity=2 LIMIT 10"
```

Or use `sqlite3 data/is7.db`.

## Rebuild

```bash
# optional: refresh/download images (skips existing files)
python3 _tools/fetch_images.py
# rebuild JSON, CSV, SQLite, Markdown docs and gallery
python3 _tools/build_database.py
```

## Notes / caveats

- Data reflects the PRTS Wiki snapshot from around 2026-12-25. IS7 is still receiving Content Expansion updates — please open an issue or submit a pull request if you have newer data.
- Event scene-to-option mapping is approximate where PRTS templates reuse labels (e.g. multiple "结束" scenes); option results and all narrative branches are preserved.
- Some item/event names are Chinese-only because PRTS is the most complete source. English titles are included for the theme and key events/items.
- Release dates: CN release from PRTS Wiki (2026-07-17); global release from Gamermir (2026-12-23).

## Contributing

Corrections, additional data, translations, and fixes are welcome. Please open an issue or submit a pull request.
