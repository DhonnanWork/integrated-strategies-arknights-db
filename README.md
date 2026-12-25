# Integrated Strategies Arknights DB

Offline database / reference for **Arknights Integrated Strategies** covering **IS2–IS7**.

Fan-made reference. Arknights assets and text belong to Hypergryph / Yostar. Primary data source: **PRTS Wiki** (Chinese), archived per theme under `themes/isN/raw/` and `themes/is7/sources/`.

## Themes

| Theme | Title | CN release (PRTS Wiki) | Events | Collectibles | Stages | Endings | Images |
|---|---|---|---:|---:|---:|---:|---:|
| **IS2** | 傀影与猩红孤钻 / Phantom & Crimson Solitaire | 2022-01-05 | 45 | 245 | 54 | 4 | 392 |
| **IS3** | 水月与深蓝之树 / Mizuki & Caerula Arbor | 2022-09-27 | 53 | 262 | 60 | 4 | 363 |
| **IS4** | 探索者的银凇止境 / Expeditioner's Joklumarkar | 2023-07-13 | 44 | 263 | 63 | 4 | 387 |
| **IS5** | 萨卡兹的无终奇语 / Sarkaz's Furnaceside Fables | 2024-07-16 | 50 | 296 | 78* | 6* | 442 |
| **IS6** | 岁的界园志异 / Sui's Garden of Grotesqueries | 2025-07-15 | 63 | 294 | 97 | 5 | 514 |
| **IS7** | 沉沦者的黑流树海 / The Black Flow of the Drowning Seekers | 2026-07-17 | 41 | 251 | 77 | 4 | 376 |

Release dates: CN release dates are from **PRTS Wiki**; IS7 global release is from **Gamermir** (2026-12-23). Global release dates for IS2–IS6 are not recorded in this snapshot.

\* IS5: 78 stage entries = 77 valid stages + 1 invalid hidden-stage placeholder; 6 endings = 5 numbered endings + 1 hidden death branch (`无迹可寻`).

Totals across IS2–IS7: **296 events**, **1,611 collectibles**, **429 stage entries** (428 with map previews), **27 endings**, **2,474 local images**.

Additional theme-specific datasets included per theme: IS2 plays/tactical items/hallucinations/Castle Notes/Backstage, IS3 symbols (`启示`/`排异`/`回响`) and deep exploration, IS4 47 foldartal and 20 collapse paradigms, IS5 54 thoughts and 9 eras, IS6 106 coins (`通宝`) and 12 presences (`岁时`), IS7 44 parts (`零件`).

## English data

Official English text is extracted from the installed **Arknights EN** game client (`roguelike_topic_table`, hot-update snapshot `26-12-23-17-57-16_8d47b8`) and stored per theme in `themes/isN/data/json/en.json`. No machine translation is used; anything present only in the Chinese source keeps its original Chinese text, has blank English fields, and is marked `zh-only`.

| Theme | Collectibles (EN/total) | Stages (EN/total) | Endings (EN/total) | EN scenes / choices | English doc |
|---|---:|---:|---:|---:|---|
| IS2 | 245/245 | 54/54 | 4/4 | 172 / 152 | [`docs/en/is2.md`](docs/en/is2.md) |
| IS3 | 262/262 | 60/60 | 4/4 | 227 / 271 | [`docs/en/is3.md`](docs/en/is3.md) |
| IS4 | 263/263 | 63/63 | 4/4 | 381 / 923 | [`docs/en/is4.md`](docs/en/is4.md) |
| IS5 | 296/296 | 77/78* | 5/6* | 328 / 357 | [`docs/en/is5.md`](docs/en/is5.md) |
| IS6 | 294/294 | 97/97 | 5/5 | 1387 / 1788 | [`docs/en/is6.md`](docs/en/is6.md) |
| IS7 | 239/251 | 64/77 | 3/4 | 338 / 396 | [`docs/en/is7.md`](docs/en/is7.md) |

The difference for IS7 is content already in the CN version but not yet in the EN game client; those rows remain in Chinese and are flagged `zh-only`. English overview: [`docs/en/README.md`](docs/en/README.md).

## Where to find things

### Unified data (repo root)

| Path | What it is |
|---|---|
| `data/integrated_strategies.db` | SQLite database for all themes — every table has a `theme` column (`is2`…`is7`) |
| `data/json/*.json` | Unified JSON exports: themes, events, events_en, collectibles, stages, endings, enemies, images |
| `data/csv/*.csv` | Unified CSV exports (spreadsheet-friendly) |
| `docs/gallery.html` | **Searchable visual gallery** — filter by theme and type; searches Chinese + official English |
| `docs/themes_overview.md` | Counts, per-theme folders, footnotes |
| `docs/en/README.md` | English layer overview, coverage table and links to per-theme English docs |
| `_tools/query.py` | CLI query helper for the unified SQLite DB (Chinese + English search) |
| `_tools/build_unified.py` | Rebuilds the unified DB / exports / gallery / English docs from `themes/*/data` |

### Per-theme folders

Each theme keeps its full original data, docs, images and archived PRTS sources:

- **IS2** — `themes/is2/` · docs start at [`themes/is2/docs/01_overview_mechanics.md`](themes/is2/docs/01_overview_mechanics.md) · report: `themes/is2/REPORT.md`
- **IS3** — `themes/is3/` · docs start at [`themes/is3/docs/01_overview.md`](themes/is3/docs/01_overview.md) · report: `themes/is3/REPORT.md`
- **IS4** — `themes/is4/` · docs start at [`themes/is4/docs/01_overview.md`](themes/is4/docs/01_overview.md) · report: `themes/is4/REPORT.md`
- **IS5** — `themes/is5/` · docs start at [`themes/is5/docs/01_overview.md`](themes/is5/docs/01_overview.md) · report: `themes/is5/REPORT.md`
- **IS6** — `themes/is6/` · docs start at [`themes/is6/docs/01_overview_mechanics.md`](themes/is6/docs/01_overview_mechanics.md) · report: `themes/is6/REPORT.md`
- **IS7** — `themes/is7/` · docs start at [`themes/is7/docs/01_overview.md`](themes/is7/docs/01_overview.md) · original IS7 build scripts in `themes/is7/_tools/`

Inside each `themes/isN/`: `data/json/`, `data/csv/`, `docs/`, `assets/images/` (with `manifest.json`), `raw/` (archived PRTS wikitext), plus the theme's scraper/parser scripts.

## Quick queries

```bash
# list themes and counts
python3 _tools/query.py themes

# search across all themes (or filter with --theme is2..is7)
python3 _tools/query.py search 沙盘
python3 _tools/query.py search 罐头 --theme is2
python3 _tools/query.py search "Hot Water Kettle" --theme is2
python3 _tools/query.py event 线人 --theme is7
python3 _tools/query.py event "Uncharted Tree" --theme is7
python3 _tools/query.py collectible 图腾 --theme is6
python3 _tools/query.py collectible "Originium Iris" --theme is2
python3 _tools/query.py stage 蓄水池 --theme is3
python3 _tools/query.py stage "Cistern" --theme is3
python3 _tools/query.py endings --theme is4
python3 _tools/query.py part 小八界

# raw SQL
python3 _tools/query.py sql "SELECT theme, name FROM collectibles WHERE rarity='2' LIMIT 10"
sqlite3 data/integrated_strategies.db
```

### SQLite tables

| Table | Contents |
|---|---|
| `themes` | Theme metadata and counts (incl. English coverage) |
| `events` | Event entries (full options/outcomes/scenes as JSON) |
| `event_options` | Flattened options; `scope='initial'` or the outcome scene name |
| `event_scenes_en` | Official English event scenes (scene ID, title, description) from the EN game client |
| `event_choices_en` | Official English event choices (choice ID, title, description, next scene) from the EN game client |
| `collectibles` | All collectibles (ID, names/effects/descriptions in CN + official EN, rarity, acquisition, `en_status`, image path/URL) |
| `stages` | Stage metadata, CN + official EN name/description, `en_status`, devices, emergency info, image path/URL |
| `stage_enemies` | Per-stage enemy rows |
| `endings` | Ending conditions, unlock steps, boss, CN + official EN name/description, `en_status`, image path/URL |
| `images` | Every local image with theme, entity type/id, path and source URL |
| `theme_data` | Full JSON for theme-specific datasets (parts, thoughts, coins, foldartal, etc.) by `kind` |

## Rebuild

Unified database, exports and gallery:

```bash
python3 _tools/build_unified.py
```

IS7 only (original build pipeline, sources in `themes/is7/sources/`):

```bash
python3 themes/is7/_tools/build_database.py
python3 themes/is7/_tools/fetch_images.py   # refresh/download images (skips existing)
```

IS2–IS6 parser/fetch scripts live in `themes/isN/scripts/`; see each theme's `REPORT.md`.

## Notes / caveats

- Data reflects PRTS Wiki snapshots taken around **2026-12-25 / 2026-12-26**. IS7 is still receiving Content Expansion updates — please open an issue or submit a pull request if you have newer data.
- Event option totals in the unified table include both initial options and options inside outcome branches; the `scope` column distinguishes them.
- Some item/event names are Chinese-only because PRTS is the most complete source; English titles are included for themes and key events/items.
- IS2–IS6 per-theme `REPORT.md` files document source URLs, known gaps and validation details.
- Image files are stored locally under each theme's `assets/images/`; `manifest.json` there and the unified `images` table record their source URLs.

## Contributing

Corrections, additional data, translations and fixes are welcome. Please open an issue or submit a pull request if you have newer data.
