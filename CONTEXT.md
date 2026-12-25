# CONTEXT.md — database contract

## Inputs

- `sources/prts_wikitext/main_page.wiki`
- `sources/prts_wikitext/events.wiki`
- `sources/prts_wikitext/collectibles.wiki`
- `sources/prts_wikitext/parts.wiki`
- `sources/prts_wikitext/database.wiki`
- `sources/prts_wikitext/stage_list_all.wiki`
- `sources/prts_wikitext/stages/*.wiki` (77 stage pages)
- other node/shop/operator wiki files in `sources/prts_wikitext/`
- rendered reference text in `sources/prts_rendered_text/`

## Process

- `_tools/parse_templates.py`: template/wikitext tokenizer.
- `_tools/parse_all.py`: parsers for events, collectibles, parts, stages, stage meta.
- `_tools/build_database.py`: reads sources, writes `data/json/`, `data/csv/`, `data/is7.db`, and generated `docs/01`–`12`.
- `_tools/fetch_images.py`: downloads item icons / stage map previews / ending CGs into `assets/images/` and writes `manifest.json`.
- `_tools/query.py`: CLI search/show helpers against SQLite.

## Outputs

- `data/is7.db`, `data/json/*.json`, `data/csv/*.csv` (now including `image_path`, `image_url`)
- `docs/01_overview.md`–`docs/12_sources.md`, `docs/gallery.html`
- `assets/images/**` (local images)
- hand-written: `README.md`, `docs/13_quick_answers.md`, `AGENTS.md`, `CONTEXT.md`

## Checks

- Counts in `docs/01_overview.md` match `data/json/meta.json`: 41 events, 251 collectibles, 44 parts, 77 stages, 4 endings.
- Every stage JSON has non-empty name/code; enemy lists align with `stage_enemies.csv`.
- SQLite tables populated (events/event_options/collectibles/parts/stages/stage_enemies/endings).
- `python3 _tools/query.py search 沙盘` returns 沙盘α/β results.
- `python3 _tools/query.py endings` lists 4 endings with steps.
- `images` table has 376 rows (251 collectibles + 44 parts + 77 stages + 4 endings); every `image_path` resolves to an existing file under `assets/images/`.
- `docs/gallery.html` has 376 cards and points at `../assets/images/...`.
