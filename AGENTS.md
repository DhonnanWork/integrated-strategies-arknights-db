# AGENTS.md — Integrated Strategies Arknights DB

Identity: offline reference database for Arknights Integrated Strategies (IS2–IS7): events, collectibles, stages, enemies, endings, theme systems, images, docs and query/build scripts.

## Where am I / where to go

- Human overview: `README.md`, `docs/themes_overview.md`, per-theme `themes/isN/docs/`
- English layer overview: `docs/en/README.md`, per-theme `docs/en/isN.md` (official EN game-client text; `zh-only` marks missing official English)
- Unified query: `data/integrated_strategies.db` via `python3 _tools/query.py ...` or `sqlite3` (search covers Chinese + English)
- Unified exports: `data/json/`, `data/csv/` (incl. `events_en.json`, `event_scenes_en.csv`, `event_choices_en.csv`)
- Searchable gallery (all themes): `docs/gallery.html`
- Per-theme data/docs/images/sources: `themes/is2/` … `themes/is7/` (`themes/isN/data/json/en.json` = official English mapping)
- Rebuild unified DB/exports/gallery: `python3 _tools/build_unified.py`
- Rebuild IS7 only: `python3 themes/is7/_tools/build_database.py`

## Task routing

| User asks | Read / run |
|---|---|
| Theme list / counts | `python3 _tools/query.py themes` or `docs/themes_overview.md` |
| Event/option outcome | `python3 _tools/query.py event <name> [--theme isN]` or `themes/isN/docs/0X_events*.md` |
| Collectible lookup | `python3 _tools/query.py collectible <name> [--theme isN]` or `themes/isN/docs/*collectibles*.md` |
| Stage / enemy composition | `python3 _tools/query.py stage <name> [--theme isN]` or `themes/isN/docs/*stages*.md` |
| Ending unlock route | `python3 _tools/query.py endings [--theme isN]` or `themes/isN/docs/*ending*.md` |
| Theme-specific system (parts, thoughts, coins, foldartal, symbols, eras…) | `theme_data` table / `themes/isN/data/json/` / theme docs |
| Source provenance / caveats | `themes/isN/REPORT.md`, `themes/is7/docs/12_sources.md` |
| See what an item/stage looks like | open `docs/gallery.html` or use `image_path` from DB |
| IS7 image refresh | `python3 themes/is7/_tools/fetch_images.py` (`--force` to redownload) |
| Add/refresh data | update theme files under `themes/isN/`, rerun `python3 _tools/build_unified.py`; for IS7 rerun `themes/is7/_tools/build_database.py` first |

Contract: `CONTEXT.md`. Generated unified `data/` and `docs/gallery.html`/`docs/themes_overview.md` come from `_tools/build_unified.py`.
