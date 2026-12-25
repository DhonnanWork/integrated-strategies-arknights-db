# REPORT — Arknights IS2 (傀影与猩红孤钻 / Phantom & Crimson Solitaire) scrape

**Workspace:** `/tmp/opencode/is2-scrape/` (self-contained; no files outside this directory were modified).
**Primary source:** PRTS Wiki Chinese — `https://prts.wiki/api.php` (`action=parse&prop=wikitext|text&format=json&formatversion=2`), archived 2026-12-25/26 (UTC).
**Reference implementation:** adapted template-parsing, clean-wiki, stage parser and image-download patterns from the IS7 `_tools/` scripts (`parse_templates.py`, `parse_all.py`, `build_database.py`, `fetch_images.py`).

## 1. Final counts (all validated)

| Dataset | Count | Notes |
|---|---|---|
| Events | **45** | `事件1`–`事件45`; 201 flattened options (100 initial + 101 in outcome scenes), 122 outcome scenes; matches raw `{{ISEvent/choose}}` = 201 and `{{ISEvent/scene}}` = 167 (45 initial + 122 outcome). |
| Collectibles | **245** | 238 sequential No.001–238 (no gaps) + 7 `PCS01`–`PCS07` (剧团之密); all templates in `长生者宝盒` parsed 1:1. |
| Stages | **54** | ISW-NO 36, ISW-DF 9, ISW-DU 4, ISW-SP 5. 36 ISW-NO have an 紧急作战 (`突袭关卡信息`) variant; 398 enemy rows; 10 device template rows. |
| Endings | **4** | 舞会终场 / 滑稽喜剧 / 盛大揭幕 / 沉默之章; bosses 卢西恩“猩红血钻”, 伤心的大锁, “剧团喉舌”, “剧作家”. |
| Squads | 10 | from main page 选择分队 table. |
| Plays (剧目) | 26 | 13 normal + 13 crimson. |
| Tactical items (战术道具) | 6 | plus 6 device icons. |
| Hallucinations | 13 base + 7 fusion | 9 original + 4 added in 重返古堡; 7 fusion pairs. |
| Deep Investigation cases | 12 | `#1 十万火急` … `#12 娱乐至上`. |
| Monthly squads | 8 | 2022年1月–2022年8月. |
| Castle Notes levels | 155 | `活动里程碑2` templates; special rewards at Lv25/58/65/80/95/110/125/140 etc. |
| Backstage nodes | 45 | preference + talent nodes. |
| Illustrations | 41 | 2 main-menu + 35 event + 4 ending illustrations. |
| Regions / node types | 6 / 8 | Ⅰ–Ⅵ + 8 node-type descriptions. |
| Images downloaded | **392 / 392 ok** | 245 collectible icons, 54 stage maps, 4 ending CGs, 26 play icons, 6 tactical item icons + 6 device icons, 10 squad icons, 41 illustrations. ~32 MB. |

## 2. Files created

```
/tmp/opencode/is2-scrape/
├── REPORT.md / README.md
├── raw/                          (10 MB)
│   ├── <64 pages>.wiki           PRTS wikitext (10 main pages + 54 stage pages)
│   ├── <64 pages>.html           PRTS rendered HTML
│   ├── <64 pages>.meta.json      page title, revid, lengths, URL
│   ├── _index.json               index of all 64 fetched pages
│   ├── _stage_titles.json        54 stage titles parsed from 关卡一览/活动关卡
│   ├── _validation.txt           validation output (79 checks, ALL PASS)
│   └── _build.log / _csv.log / _images.log
├── data/json/                    (624 KB, 18 files)
│   ├── meta.json                 theme CN/EN, dates, counts, source URLs
│   ├── events.json               45 events w/ options, outcomes, notes, source
│   ├── collectibles.json         245 collectibles w/ rarity, price, badge, effect, desc, condition, acquisition
│   ├── stages.json               54 stages w/ normal fields, emergency variants, enemies, devices, summon sequences, quick count
│   ├── endings.json              4 endings w/ boss, stage, condition, unlock steps, key collectibles
│   ├── squads.json, plays.json, tactical_items.json
│   ├── hallucinations.json       {basic:[13], fusions:[7]}
│   ├── deep_investigation.json, monthly_squads.json
│   ├── castle_notes.json, backstage.json, illustrations.json, difficulties.json
│   └── regions.json, node_types.json, investment.json
├── data/csv/                     (364 KB, 20 files)
│   ├── collectibles.csv, events.csv, event_options.csv, event_outcomes.csv
│   ├── stages.csv, stage_enemies.csv, stage_emergency.csv, stage_devices.csv
│   ├── endings.csv, squads.csv, plays.csv, tactical_items.csv
│   ├── hallucinations_basic.csv, hallucinations_fusions.csv
│   ├── deep_investigation.csv, monthly_squads.csv, castle_notes.csv
│   ├── backstage.csv, illustrations.csv, difficulties.csv
├── docs/                         (304 KB, 7 Markdown files)
│   ├── 01_overview_mechanics.md  identity, counts, modes, difficulty, squads, regions, node types, unique mechanics, investment
│   ├── 02_endings.md             all endings, unlock routes, dependency flow
│   ├── 03_events.md              all 45 events with every option & outcome scene
│   ├── 04_collectibles.md        all 245 collectibles grouped by series
│   ├── 05_stages.md              all 54 stages with enemies, emergency intel, devices
│   ├── 06_theme_systems.md       plays, tactical items, hallucinations, deep investigation, monthly squads, Castle Notes, Backstage, illustrations, difficulties
│   └── 07_quick_reference.md     counts, ending lookup, quick enemy sheet, stage index, mappings, file map
├── assets/images/                (32 MB, 392 files + manifest.json)
│   ├── collectibles/001.png … 238.png, PCS01.png … PCS07.png
│   ├── stages/ro1_*.jpg          54 map previews (resized to 1000px JPEG)
│   ├── endings/ending_1.jpg … ending_4.jpg
│   ├── plays/play_1.png … play_26.png
│   ├── tactical/tactical_1..6.png + device_1..6.png
│   ├── squads/squad_1..10.png
│   ├── illustrations/ill_01..41.png (640px thumbnails)
│   └── manifest.json             [{type,id,name,path,source_url,ok,message}, …]
└── scripts/
    ├── fetch_wiki.py             API fetcher with browser headers + cache
    ├── wiki_utils.py             template-aware clean_wiki, template parser
    ├── parse_templates.py        adapted from IS7 reference
    ├── build_data.py             builds all data/json from raw/*.wiki
    ├── export_csv.py             builds all data/csv from data/json
    ├── fetch_images.py           downloads images + manifest.json
    ├── render_docs.py            renders docs/*.md from data/json
    └── validate.py               validation suite → raw/_validation.txt
```

## 3. Source URLs used

Main pages fetched with `action=parse` (wikitext + HTML + revid archived):

- Main theme page: <https://prts.wiki/w/傀影与猩红孤钻> (identity, mechanics, difficulty, squads, regions, nodes, endings, Castle Notes, Backstage, update history)
- Events: <https://prts.wiki/w/傀影与猩红孤钻/事件一览> (45 events)
- Collectibles (长生者宝盒): <https://prts.wiki/w/傀影与猩红孤钻/长生者宝盒> (245 collectibles; note `/猩红珍藏` says it does **not** contain collectible info and links here)
- Theme gallery / systems: <https://prts.wiki/w/傀影与猩红孤钻/猩红珍藏> (illustrations, monthly stories, tactics, plays, hallucinations, tips)
- Squads template: <https://prts.wiki/w/傀影与猩红孤钻/小队编队>
- Monthly squads: <https://prts.wiki/w/傀影与猩红孤钻/月度小队>
- Deep Investigation: <https://prts.wiki/w/傀影与猩红孤钻/深入调查>
- Merchant: <https://prts.wiki/w/傀影与猩红孤钻/诡意行商> (archived raw; interaction dialogue not structured)
- Enemy count quick sheet: <https://prts.wiki/w/傀影与猩红孤钻/关卡敌人数量速查>
- Stage list: <https://prts.wiki/w/关卡一览/活动关卡> (section `==傀影与猩红孤钻==` → category + floor + expansion markers)
- 54 individual stage pages, e.g.:
  - <https://prts.wiki/w/ISW-NO_与虫为伴>
  - <https://prts.wiki/w/ISW-DF_覆水难收>, <https://prts.wiki/w/ISW-DF_别无所求>, <https://prts.wiki/w/ISW-DF_诸事不顺>, <https://prts.wiki/w/ISW-DF_再启新篇>
  - <https://prts.wiki/w/ISW-DU_鸭爵的戏剧> … <https://prts.wiki/w/ISW-SP_观察>

Image sources:

- Collectible icons: `https://torappu.prts.wiki/assets/roguelike_topic_itempic/{iconId}.png` (245 unique iconIds, all 200).
- Stage maps: `https://torappu.prts.wiki/assets/map_preview/{stage_id}.png` (all 54 `ro1_*` ids, 200).
- Ending CGs, play/tactical/squad icons, illustrations: resolved via `action=query&prop=imageinfo&iiprop=url|size|mime` from `media.prts.wiki` (e.g. `Avg 24 RL01.png` → `https://media.prts.wiki/6/6a/Avg_24_RL01.png`).
- `assets/images/manifest.json` contains per-file `type`, `id`, `name`, `path`, `source_url`, `ok`, `message` for all 392 files.

API requests used browser-like headers (`User-Agent`, `Accept`, `Accept-Language: zh-CN`, `Referer: https://prts.wiki/`); no 403 persisted once full headers were sent. Page titles were discovered via `action=query&list=allpages&apprefix=傀影与猩红孤钻` and targeted API searches.

## 4. Validation

`python3 scripts/validate.py` → **79 checks, ALL PASS** (saved in `raw/_validation.txt`). It checks:
- every JSON file parses;
- event count/keys, flattened option count (= raw `ISEvent/choose` = 201), scene count (= raw `ISEvent/scene` = 167), event types;
- collectible count (= raw templates = 245), sequential IDs 001–238 with no gaps, PCS01–07, series counts;
- 54 stage pages match stage list order, unique ids, category counts, 36 emergency variants (= raw `突袭关卡信息`), 398 enemy rows, quick counts, floors, expansion markers;
- endings count and key collectible IDs resolve;
- 64 raw `.wiki` pages + `_index.json`, all 54 stage files present;
- image manifest 392 rows, all `ok`, all files exist; all collectible icons and stage maps present;
- all expected CSV row counts;
- all 7 docs exist and are non-trivial.

## 5. Caveats / known gaps

1. **Event type inference:** only 4 events carry an explicit `etype` in wikitext (`扎营`=不期而遇, `安全的角落`=安全的角落, `微型舞台`=幕间余兴, `历史馈赠`=古堡馈赠). The remaining 41 default to `不期而遇`. Events **41–45** (`珍品处理者`, `暴殄天物`, `鼠胆神偷`, `命运馈赠`) have no `floor` field on PRTS; they are kept with `floors: ""` and type 不期而遇. Event 39 (`安全的角落`) and 40 (`微型舞台`) also have empty floors.
2. **Event option → outcome linkage:** PRTS scene `dest=N` numbers are stored, but the wikitext does not map destinations to explicit scene indices; all outcome scenes and their options are preserved in order (same approach as IS7 reference). `desc`-mode options are result markers without labels; in flattened options they appear as rows with empty `label` and text in `result`.
3. **DU/SP floors are inferred:** individual stage pages leave `所属区域=-`; floors for ISW-DU and ISW-SP stages were taken from their triggering events on the main page (e.g. 鸭爵的戏剧 ← 鸭爵主演？ floors I,II; 自缚 ← 别打扰他们 floors II,III). This mapping is also in `stages.json` as `battle_event` / `battle_event_floors`.
4. **Expansion II markers:** `[Ⅱ]` in the 活动关卡 stage list marks 8 stages added in 内容拓展Ⅱ: ISW-NO 死斗/先来后到/雕匠与石像/雪山上的来客/隔岸观火, ISW-DF 再启新篇, ISW-SP 自缚/观察. This is stored as `dlc: "内容拓展Ⅱ"`.
5. **Enemy counts:** two values exist — the per-page `敌人数量` range (includes randomized extras) and the `关卡敌人数量速查` base sheet (only covers ISW-NO, 36 stages; excludes 鸭爵/高普尼克/流泪小子/圆仔). Both are stored (`enemy_count`, `quick_enemy_count`).
6. **Stage devices:** only 10 `{{关卡装置}}` device templates exist; 37 pages have a semantic `{{#set:|关卡装置=...}}` property (stored as `device_names_from_set`) not expanded into full device objects.
7. **Collectible unlock/acquisition text:** derived from PRTS `条件` / `获取`; many shop items have no explicit acquisition text (`acquisition: ""`), and a few unlock conditions are hidden behind `{{模糊}}` on PRTS and are included as revealed by the wiki source. `badge` is mainly `noshop`; `purchasable` only populated where the wiki sets `可否购买=是`.
8. **Summon sequences / in-stage dialogue:** `ISW-DF 别无所求` (and possibly others) has `敌人召唤序列` stored; in-stage story `#invoke:IngameStory` dialogue is not parsed (only present in raw wikitext).
9. **Not structured:** music gallery (`音乐鉴赏`), medal set (`蚀刻章套组`), merchant dialogue (`诡意行商`), monthly communication logs in `猩红珍藏` (text remains in raw), exploration intel board tips. Raw wikitext for all of them is archived.
10. **2025 rework (`重返古堡`)** is reflected where PRTS reflects it: 15 progressive difficulties, 10 collectibles No.229–238, 4 added base hallucinations (狂乱/焦虑/痴愚/颓废), 13 crimson plays, 7 fusion combos. Some older PRTS sections (legacy 三难度 table) are labelled `mode: legacy`.
11. **Images:** stage maps converted PNG→JPEG (max width 1000), ending CGs PNG→JPEG (max 900), illustrations are 640px thumbnails; collectible/play/tactical/squad icons are original PNGs. Total ~32 MB. All downloads succeeded.
12. **Snapshot:** PRTS is community-edited; data reflects the 2026-12-26 fetch. Re-run order: `fetch_wiki.py` → `build_data.py` → `export_csv.py` → `fetch_images.py` → `render_docs.py` → `validate.py`.
