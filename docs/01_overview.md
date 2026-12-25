# Arknights IS7 — 沉沦者的黑流树海 / The Black Flow of the Drowning Seekers

This folder is a local database and reference for Arknights Integrated Strategies #7 (IS7).

## Quick facts

| Field | Value |
|---|---|
| Chinese title | 沉沦者的黑流树海 |
| English title | The Black Flow of the Drowning Seekers |
| CN release | 2026-07-17 |
| Global release | 2026-12-23 (reported; check in-game) |
| CN end date | 2027-03-10 16:00 |
| Unlock | Clear Main Story 3-8 |
| Endings | 4 (Ending 4 added in Content Expansion I) |
| Events | 41 (PRTS event page, including variants/special nodes) |
| Collectibles | 251 |
| Parts / 零件 | 44 (16 加工品, 19 自然物, 9 概念体) |
| Stages | 77 |
| Unique enemies listed in stages | 358 |
| Local images | 376 icons/maps/CGs in `assets/images/` |
| Visual gallery | `docs/gallery.html` |

## What is unique about IS7

- **Non-linear floor map**: instead of a straight node chain, each floor is a grid-like map with paths; movement costs **Action Points (行动力 / AP)**. You reveal nodes as you approach.
- **Three-part economy**: Originium Ingots (源石锭), Hope (希望), Life Points/Shields, and the new **Parts (零件)** system:
  - **加工品 (Processed parts)**: movement tools (teleports, extra range, special node access).
  - **自然物 (Natural objects)**: investments that increase in value over time; can be sold or used in events.
  - **概念体 (Conceptual entities)**: passive/conditional buffs that activate on certain node types.
- **Exits / 险路尽头 vs 险路小径**: 险路尽头 converts leftover AP into Hope and allows stored recruitment vouchers; 险路小径 carries leftover AP forward and gives a precious processed part.
- **New nodes**: 应急助力 (emergency hire), 秘境行商 (Mechanist shop + seed cultivation), 曲折密道 (paired teleport), 羽瞰点 (reveal vision), 居民据点/流窜居民 (mobile enemy markers), 误入奇境 (hidden tree-hole floor), 先行一步 (send an operator ahead), 实托邦/理想源 (utopia area effects), 追猎 (hunt if AP runs out).
- **4 endings** with route-defining collectibles and conditions. See `docs/03_regions_and_endings.md`.

## Folder map

| Path | What it contains |
|---|---|
| `data/is7.db` | SQLite database (all tables) |
| `data/json/` | Structured JSON: events, collectibles, parts, stages, enemies, endings, meta |
| `data/csv/` | CSV exports for spreadsheets |
| `assets/images/` | Local item icons (collectibles/parts), stage maps, ending CGs + `manifest.json` |
| `docs/gallery.html` | **Searchable visual gallery** with all item icons, stage maps and ending CGs |
| `docs/01_overview.md` | This overview |
| `docs/02_mechanics.md` | Core mechanics + start/difficulty text from PRTS |
| `docs/03_regions_and_endings.md` | Areas/floors, ending conditions and steps |
| `docs/04_node_types.md` | All map node types |
| `docs/05_events.md` | All events with options/outcomes |
| `docs/06_collectibles.md` | All 251 collectibles |
| `docs/07_parts.md` | All 44 parts |
| `docs/08_stages.md` | All 77 stages, enemy lists, emergency intel |
| `docs/09_operators_merchants.md` | Special operators, emergency hire, shops |
| `docs/10_meta_progression.md` | Monthly commissions, source stack, Life Game tech tree |
| `docs/11_lore_database.md` | Lore database index (utopias, endings transcripts, tags) |
| `docs/13_quick_answers.md` | Quick answers: Uncharted Tree, Informant, Originium Formula Transformer, endings |
| `sources/prts_wikitext/` | Archived source wikitext |
| `sources/prts_rendered_text/` | Full rendered text dumps from PRTS |
| `_tools/query.py` | Quick CLI query helper for `data/is7.db` |

## Search examples

```bash
python3 _tools/query.py search 沙盘
python3 _tools/query.py event 线人
python3 _tools/query.py collectible 怦然信标
python3 _tools/query.py part 小八界
python3 _tools/query.py stage 猎犬病原
```

Image fields are included in the SQLite tables (`image_path`, `image_url`), `data/json/`, and `data/csv/`. The `images` table lists every downloaded file with its entity type/id and original source URL.
