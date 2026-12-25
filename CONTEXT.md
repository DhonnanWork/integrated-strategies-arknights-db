# CONTEXT.md — database contract

## Inputs

- Per-theme structured data: `themes/isN/data/json/*.json` (plus `data/csv/`), `N` = 2..7
- Per-theme official English data: `themes/isN/data/json/en.json` (extracted from the local Arknights EN game client `roguelike_topic_table`; no machine translation)
- Per-theme image manifests: `themes/isN/assets/images/manifest.json`
- Per-theme archived sources: `themes/isN/raw/` (IS7: `themes/is7/sources/`)
- IS7 parser inputs: `themes/is7/sources/prts_wikitext/` + `themes/is7/sources/prts_rendered_text/`

## Process

- `_tools/build_unified.py`: normalizes IS2–IS7 events/collectibles/stages/enemies/endings/images, merges official English fields from `en.json`, writes `data/integrated_strategies.db`, unified `data/json/`, `data/csv/`, `docs/gallery.html`, `docs/themes_overview.md`, and `docs/en/README.md` + `docs/en/isN.md`.
- `_tools/query.py`: CLI query helper for the unified SQLite DB (supports `--theme is2..is7`).
- `themes/isN/scripts/`: per-theme fetchers/parsers/builders (IS2–IS6).
- `themes/is7/_tools/`: original IS7 pipeline (`parse_templates.py`, `parse_all.py`, `build_database.py`, `fetch_images.py`, `query.py`).

## Outputs

- `data/integrated_strategies.db` (tables: `themes`, `events`, `event_options`, `event_scenes_en`, `event_choices_en`, `collectibles`, `stages`, `stage_enemies`, `endings`, `images`, `theme_data`)
- `data/json/*.json`, `data/csv/*.csv`
- `docs/gallery.html` (all themes, all local images, CN+EN search), `docs/themes_overview.md`
- `docs/en/README.md`, `docs/en/is2.md` … `docs/en/is7.md` (official English docs; `zh-only` where EN client lacks text)
- per-theme `themes/isN/data/`, `themes/isN/docs/`, `themes/isN/assets/images/`
- hand-written: `README.md`, `AGENTS.md`, `CONTEXT.md`

## Checks

- `python3 _tools/build_unified.py` succeeds; counts per theme:
  - IS2: 45 events / 245 collectibles / 54 stages / 4 endings / 392 images
  - IS3: 53 / 262 / 60 / 4 / 363
  - IS4: 44 / 263 / 63 / 4 / 387
  - IS5: 50 / 296 / 78 (77 valid) / 6 (5 numbered + hidden death) / 442
  - IS6: 63 / 294 / 97 / 5 / 514
  - IS7: 41 / 251 / 77 / 4 / 376
- Every `collectibles.image_path`, valid `stages.image_path` and numbered `endings.image_path` resolves to an existing file under `themes/isN/assets/images/`.
- `python3 _tools/query.py themes` lists 6 themes.
- `python3 _tools/query.py endings --theme is3` lists 4 endings.
- `python3 _tools/query.py search 沙盘` finds IS7 results; `python3 _tools/query.py search 罐头 --theme is2` finds IS2/IS7 entries.
- `docs/gallery.html` contains 2,474 image cards across themes and filters by theme + type.
