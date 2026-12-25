# AGENTS.md — Arknights IS7 database

Identity: offline reference database for Arknights Integrated Strategies 7 (沉沦者的黑流树海 / The Black Flow of the Drowning Seekers).

## Where am I / where to go

- Human overview: `README.md`, `docs/01_overview.md`
- Query data: `data/is7.db` via `python3 _tools/query.py ...` or `sqlite3 data/is7.db`
- Structured exports: `data/json/`, `data/csv/`
- Docs: `docs/01_overview.md` … `docs/13_quick_answers.md`
- Raw sources: `sources/prts_wikitext/`, `sources/prts_rendered_text/`
- Rebuild: `python3 _tools/build_database.py` (reads `sources/prts_wikitext/`)

## Task routing

| User asks | Read / run |
|---|---|
| Event/option outcome | `python3 _tools/query.py event <name>` or `docs/05_events.md` |
| Collectible / part lookup | `docs/06_collectibles.md`, `docs/07_parts.md` or query script |
| Stage / enemy composition | `docs/08_stages.md` or `python3 _tools/query.py stage <name>` |
| Ending unlock route | `docs/03_regions_and_endings.md`, `docs/13_quick_answers.md` |
| Mechanics / difficulty / tech tree | `docs/02_mechanics.md`, `docs/10_meta_progression.md` |
| Source provenance | `docs/12_sources.md` |
| See what an item/stage looks like | open `docs/gallery.html` or use image_path from DB |
| Refresh images | `python3 _tools/fetch_images.py` (`--force` to redownload) |
| Add/refresh data | update `sources/prts_wikitext/`, rerun `_tools/build_database.py`, check generated docs |

Contract: `CONTEXT.md`. Keep generated `data/` and most docs in sync via `build_database.py`; hand-written quick answers live in `docs/13_quick_answers.md` and `README.md`.
