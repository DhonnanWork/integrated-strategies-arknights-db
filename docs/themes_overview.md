# Integrated Strategies Arknights DB — themes overview

Fan-made offline reference for Arknights Integrated Strategies **IS2–IS7**. Arknights assets and text belong to Hypergryph / Yostar.

| Theme | Name (CN / EN) | CN release (PRTS Wiki) | Events | Collectibles (EN) | Stages (EN) | Endings (EN) | Images |
|---|---|---:|---:|---:|---:|---:|---:|
| IS2 | 傀影与猩红孤钻 / Phantom & Crimson Solitaire | 2022-01-05 16:00:00 | 45 | 245 (245) | 54 (54) | 4 (4) | 392 |
| IS3 | 水月与深蓝之树 / Mizuki & Caerula Arbor | 2022-09-27 16:00:00 | 53 | 262 (262) | 60 (60) | 4 (4) | 363 |
| IS4 | 探索者的银凇止境 / Expeditioner's Jǫklumarkar | 2023-07-13 16:00:00 | 44 | 263 (263) | 63 (63) | 4 (4) | 387 |
| IS5 | 萨卡兹的无终奇语 / Sarkaz's Furnaceside Fables | 2024-07-16 16:00:00 | 50 | 296 (296) | 78 (77) | 6 (5) | 442 |
| IS6 | 岁的界园志异 / Sui's Garden of Grotesqueries | 2025-07-15 16:00:00 | 63 | 294 (294) | 97 (97) | 5 (5) | 514 |
| IS7 | 沉沦者的黑流树海 / The Black Flow of the Drowning Seekers | 2026-07-17 | 41 | 251 (239) | 77 (64) | 4 (3) | 376 |

Release dates: CN dates are from PRTS Wiki. IS7 global release is from Gamermir. Global dates for IS2–IS6 are not recorded in this snapshot.

Notes:
- IS2 collectibles include 238 numbered entries plus 7 PCS (`剧团之密`) entries.
- IS4 also has 47 foldartal, 20 collapse paradigms and a deep-investigation ending (`短暂光芒`) in `themes/is4/data/json/endings_extra.json`.
- IS5 has 78 stage entries = 77 valid + 1 invalid hidden-stage placeholder (`(ISW-DF_%3F%3F%3F)`); its 6 endings = 5 numbered endings + hidden death branch `无迹可寻`.
- IS6 has 106 coins (`通宝`) and 12 presences (`岁时`) as extra datasets.
- IS7 also includes 44 parts (`零件`: 16 加工品, 19 自然物, 9 概念体) in `themes/is7/data/json/parts.json`.
- Event option totals include both initial options and options inside outcome scenes (the `scope` column distinguishes them).

## English layer

Official English text from the installed **Arknights EN** game client (`roguelike_topic_table`, snapshot `26-12-23-17-57-16_8d47b8`) is stored in `themes/isN/data/json/en.json` and merged into the unified database/JSON/CSV as `name_en`, `effect_en`, `description_en`, `acquisition_en`, `desc_en`, `en_status` plus the `event_scenes_en` / `event_choices_en` tables. No machine translation is used. Entries missing from the EN client keep their original Chinese text, have blank English fields, and are marked `zh-only`.

- English overview and coverage: `docs/en/README.md`
- Per-theme English docs: `docs/en/is2.md` … `docs/en/is7.md`
- Gallery supports English search/display and shows `zh-only` status where official English text is missing.

## Per-theme folders

| Theme | Data | Docs | Images | Sources |
|---|---|---|---|---|
| IS2 | `themes/is2/data/` | `themes/is2/docs/` | `themes/is2/assets/images/` | `themes/is2/raw/` |
| IS3 | `themes/is3/data/` | `themes/is3/docs/` | `themes/is3/assets/images/` | `themes/is3/raw/` |
| IS4 | `themes/is4/data/` | `themes/is4/docs/` | `themes/is4/assets/images/` | `themes/is4/raw/` |
| IS5 | `themes/is5/data/` | `themes/is5/docs/` | `themes/is5/assets/images/` | `themes/is5/raw/` |
| IS6 | `themes/is6/data/` | `themes/is6/docs/` | `themes/is6/assets/images/` | `themes/is6/raw/` |
| IS7 | `themes/is7/data/` | `themes/is7/docs/` | `themes/is7/assets/images/` | `themes/is7/raw/` |

## Unified data (repo root)

- `data/integrated_strategies.db` — SQLite database with `theme` column on every table
- `data/json/*.json` — unified JSON exports
- `data/csv/*.csv` — unified CSV exports
- `docs/gallery.html` — searchable gallery for all themes and image types
- `docs/themes_overview.md` — this file

Rebuild: `python3 _tools/build_unified.py`
