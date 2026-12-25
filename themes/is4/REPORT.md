# IS4 Scrape Report — 探索者的银凇止境 / Expeditioner's Joklumarkar

Workspace: `/tmp/opencode/is4-scrape/` (no changes made to the main IS database repo; no git commits).

## Summary

Comprehensive PRTS Wiki Chinese scrape of Arknights Integrated Strategies #4. All key pages and all 63 stage pages were archived as raw wikitext, parsed into structured JSON/CSV, rendered into readable Markdown docs, and 387/387 images (icons, maps, CGs) were downloaded with a manifest.

## Counts (validated against raw wikitext)

| Dataset | Count | Notes |
|---|---:|---|
| Events (`events.json`) | **44** | 不期而遇 37 + 命运所指 1, 得偿所愿 1, 安全的角落 1, 兴致盎然 1, 失与得 1, 先行一步 1, 树篱之途 1 |
| Event options rows (`events_options.csv`) | **279** | Start options + nested outcome options; includes 2 info-only entries |
| Collectibles (`collectibles.json`) | **263** | No.001–263: 多元奇物 18, 生存助力 33, 斗争之物 93, 专业工具 41, 巧用收藏 28, 支援道具 6, 调查装备 6, 叙事珍奇 3, 泰拉之密 8, 尘封遗物 27; 96 unlock conditions, 13 special acquisitions |
| Stages (`stages.json`) | **63** | 一般作战/紧急作战 36 (all have 突袭 emergency variants), 险路恶敌 14, 鸭爵与雇员 4, 特殊挑战 7, 坎诺特的挑战 2; 12 added in DLC II; 2 ¬ΔS stages |
| Stage enemy rows (`stages_enemies.csv`) | **579** | Includes counts, lower bounds, levels and extra stat fields (HP/ATK etc.) |
| Endings (`endings.json`) | **4** | 越过群山, 直至冬夜降临, 自深处的一瞥, 终始; plus 短暂光芒 in `endings_extra.json` (深入调查 only) |
| Foldartal (`foldartal.json`) | **47** | 布局 21, 本因 22, 修辞 4; full effects, chants, divination, notes, conditions |
| Collapse paradigms (`collapse_paradigms.json`) | **20** | 10 base/advanced groups (2 hidden groups = 4 paradigms) |
| Regions (`regions.json`) | **8** | 7 floors + hidden 深埋迷境 |
| Squads (`squads.json`) | **13** | Including 4 DLC squads (14/15/16/17) |
| Expeditioner profiles (`expeditioner_profiles.json`) | **8** | 2023-07 → 2024-02 monthly squads |
| Deep investigation (`deep_investigation.json`) | **13** | 4 categories (#0-0; #1-1..1-6; #2-1..2-3; #3-1..3-3) |
| Rogue Trader dialogue lines (`trader_dialogue.json`) | **89** | Cleaned dialogue records from 诡意行商 |
| Raw wikitext files (`raw/`) | **75** | 12 key pages + 63 stage pages |
| Images (`assets/images/`) | **387** | collectibles 263, foldartal 47, collapse 10, stages 63, endings 4; manifest 387 entries all ok |
| Docs (`docs/`) | **8** | Over 2,700 lines |

Validation script `_tools/validate.py`: **all 36 checks passed, 0 errors** (JSON parses, raw counts match, CSV row counts match JSON, all image files exist, all docs present).

## Files created

### Raw (`raw/`)
- `探索者的银凇止境.wikitext` (main theme page: mechanics, regions, squads, endings, meta progression)
- `探索者的银凇止境__事件一览.wikitext`
- `探索者的银凇止境__仪式用品索引.wikitext` (collectibles No.001–263)
- `探索者的银凇止境__冬夜展览馆.wikitext` (collapse paradigms, endings story parts, lore)
- `探索者的银凇止境__密文板.wikitext` (template) and `探索者的银凇止境__密文板研究.wikitext` (47 foldartal)
- `探索者的银凇止境__密文板图标.wikitext`
- `探索者的银凇止境__探索者档案.wikitext`
- `探索者的银凇止境__深入调查.wikitext`
- `探索者的银凇止境__诡意行商.wikitext`
- `探索者的银凇止境__关卡敌人数量速查.wikitext`
- `关卡一览__活动关卡.wikitext` (§探索者的银凇止境 stage tables)
- 63 × `ISW-NO_*.wikitext`, `ISW-DF_*.wikitext`, `ISW-SP_*.wikitext`

### Structured JSON (`data/json/`)
- `meta.json` — theme CN/EN names, run dates, unlock, counts, systems, full source list (75 page URLs), generation timestamp
- `events.json` — 44 events with key, seq, title, type, floors, image, description, options (mode/icon/requirement/result/extra/dest/dest_ref), outcomes (scene index/type/title/text/options), full scenes
- `collectibles.json` — 263 items: no/id/name/iconId/rarity(+CN)/price/category/effect/variants(normal/cold/frozen/polar)/description/badges/notes/condition/acquisition
- `stages.json` — 63 stages: title/code/name/id/category/floor/dlc/alt_12plus/difficulty/deploy_limit/initial_cost/cost_limit/life_points/enemy_count/map_size/min_time/desc/intel/emergency/normal/enemies/devices/source URL
- `endings.json` — 4 regular endings: id/code/name CN+EN/condition/boss stages/alt stage/boss name/CG/story link/unlock_steps/story_parts/notes
- `endings_extra.json` — 深入调查 ending 短暂光芒
- `foldartal.json` — 47 boards
- `collapse_paradigms.json` — 10 base/advanced groups (20 paradigms) with flavor/effect/notes/hidden flag/icon
- `regions.json` — 8 regions with description/node length/max branches/layout/lose title & description
- `squads.json`, `expeditioner_profiles.json`, `deep_investigation.json`, `trader_dialogue.json`

### CSV (`data/csv/`)
- `events.csv` (44), `events_options.csv` (279), `collectibles.csv` (263), `stages.csv` (63), `stages_enemies.csv` (579), `endings.csv` (5 incl. deep investigation), `foldartal.csv` (47), `collapse_paradigms.csv` (10), `regions.csv` (8), `squads.csv` (13)

### Docs (`docs/`)
- `01_overview.md` — identity, counts, directory map, systems summary
- `02_mechanics.md` — difficulty, anti-interference index, collapse tables, foldartal rules, foresight, chests, meta systems, regions, squads, profiles, deep investigation
- `03_endings.md` — all endings, conditions, bosses, step-by-step unlock routes, story parts, key items/events
- `04_events.md` — event index + every event's options, requirements, results, outcomes and nested options
- `05_collectibles.md` — all 263 entries grouped by category with full effects/descriptions/conditions
- `06_stages.md` — stage index + every stage stats/desc/intel/emergency variant/enemies/devices
- `07_foldartal_collapse.md` — all 47 foldartal tables + divination texts + all 20 collapse paradigms
- `08_quick_reference.md` — ending routes, counts, stage list by floor, event index, special collectibles

### Images (`assets/images/`)
- `collectibles/{id}.png` — 263 icons from `https://torappu.prts.wiki/assets/roguelike_topic_itempic/{iconId}.png`
- `stages/{stage_id}.jpg` — 63 map previews (PNG from `https://torappu.prts.wiki/assets/map_preview/{stage_id}.png`, resized to 1000px JPEG)
- `foldartal/{no:02d}_{name}.png` — 47 icons resolved via PRTS `imageinfo` (`File:密文板 {name}.png` on media.prts.wiki)
- `collapse/paradigm_{1..10}.png` — 10 paradigm icons (`File:集成战略 4 坍缩范式 N.png`)
- `endings/ending_{1..4}.jpg` — 4 ending CGs (`File:Avg_pic_rogue_3_31/32/33/35.png`, resized to 900px JPEG)
- `manifest.json` — 387 entries mapping `type`, `id`, `name`, `path`, `source_url`, `ok`, `message`, `source_file`

### Tools (`_tools/`)
- `prts.py` — PRTS API helper with browser headers, caching, allpages/search/discovery
- `build.py` — full parser/builder (raw wikitext → JSON/CSV/meta)
- `build_docs.py` — Markdown documentation generator
- `fetch_images.py` — concurrent image downloader + manifest writer
- `validate.py` — consistency validator
- `stage_titles.json`, `build_stats.json`

## Source URLs used

PRTS API endpoint: `https://prts.wiki/api.php` with `action=parse&page=<title>&prop=wikitext&format=json&formatversion=2`, headers:
`User-Agent: Mozilla/5.0 ... Chrome/131.0 Safari/537.36`, `Accept: application/json,text/html;q=0.9,*/*;q=0.8`, `Accept-Language: zh-CN,zh;q=0.9,en;q=0.8`, `Referer: https://prts.wiki/`.

Key pages (`https://prts.wiki/w/<title>`):
- `探索者的银凇止境`
- `探索者的银凇止境/事件一览`
- `探索者的银凇止境/仪式用品索引`
- `探索者的银凇止境/冬夜展览馆`
- `探索者的银凇止境/密文板`, `/密文板图标`, `/密文板研究`
- `探索者的银凇止境/探索者档案`
- `探索者的银凇止境/深入调查`
- `探索者的银凇止境/诡意行商`
- `探索者的银凇止境/关卡敌人数量速查`
- `关卡一览/活动关卡`
- 63 stage pages `ISW-NO *`, `ISW-DF *`, `ISW-SP *` (full list in `meta.json` → `sources` and `data/csv/stages.csv`)

Discovery: `action=query&list=allpages&apprefix=探索者的银凇止境`; stage titles from the `关卡一览/活动关卡` §探索者的银凇止境 tables.
Image URLs discovered via `action=query&prop=imageinfo&iiprop=url` for PRTS-hosted files, plus known `torappu.prts.wiki/assets/...` patterns verified from other IS scrapers.

## Caveats / known gaps

1. **Story prose not exported into JSON/docs**: 冬夜展览馆 ending story parts (PART 1–4 texts) and 队员访谈录 full prose remain in `raw/探索者的银凇止境__冬夜展览馆.wikitext`; `endings.json` includes part titles and unlock requirements only.
2. **Event count is 44 blocks** as present on `事件一览` (event blocks keyed 事件1–28, ex1–3, story1–3, chest, safe, ent1–3, sacrifice1/1a/2, scout, 迷境). Some events have internal scene variants (e.g. operator-specific 命运所指 branches) preserved as extra scenes/outcome options and info-only options.
3. **Stage floor for 鸭爵与雇员 / 特殊挑战 / 坎诺特的挑战** is empty string: PRTS's stage-list table does not assign floors to those categories. Floors for all other stages are taken from the stage-list table (Ⅰ–Ⅵ, ¬ΔS).
4. **Emergency variants** use PRTS template `突袭关卡信息` with 子类型=紧急作战; 36 stages have them (all 一般作战/紧急作战). Boss/special stages have only normal info on their page; 12+ variants are separate stage pages (e.g. 深寒造像, 虚无之偶, 哨兵, 迈入永恒).
5. **Enemy data** comes from each page's `敌方情报` template; counts are as shown (ranges like `15~16`, `数量下限` preserved). Extra enemy stats (e.g. 敌人N生命值/攻击力) are kept in `extra`.
6. **Collectible prices**: PRTS notes base prices are theoretical by rarity and some collectibles are not sold in 诡意行商. Rarity mapping assumed 0=低/8, 1=中/12, 2=高/16 per PRTS notice.
7. **Collapse paradigm pairing**: paired sequentially by shared icon (`集成战略 4 坍缩范式 1..10.png`), first = base, second = advanced. Hidden flag set for icons 9–10.
8. **Foldartal `no`** is sequential dataset order (grouped 布局 → 本因 → 修辞), not an official in-game ID; PRTS has no numeric IDs in the template.
9. **Ending 短暂光芒** is included in `endings_extra.json` and `endings.csv` (id 5) but not in `endings.json` main 4 to keep main endings count aligned with PRTS `===Ending 01–04===`.
10. **Trader dialogue** is extracted from `<p>` dialogue cells on `诡意行商`; group labels (default/new/etc.) are not retained in JSON, and 5 cleaned lines may be duplicated/legacy ("已删除文本" rows are filtered).
11. **Deep investigation `rewards`** keeps both a cleaned concatenated string and a structured `rewards_list`; `initial_hold` collectible IDs are 3-digit strings matching collectibles.json IDs.
12. **Images**: 387/387 succeeded. Stage maps and ending CGs are converted to JPEG locally (Pillow) to reduce size; original PNGs remain at source URLs in manifest. No region floor icons were downloaded (not requested).
13. **消息/本月委托栏/科考记录 reward tables and full 文化比较 tree** are only summarized in `02_mechanics.md`; raw tables remain in `raw/探索者的银凇止境.wikitext`.
14. PRTS page `探索者的银凇止境/密文板图标` was archived for icon metadata but no JSON export was built from it (icon filenames resolved via `密文板 {name}.png`).
