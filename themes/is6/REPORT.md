# IS6「岁的界园志异 / Sui's Garden of Grotesqueries」Scrape Report

- **Scope**: Arknights Integrated Strategies #6, CN PRTS Wiki primary source (`rogue_5` game asset prefix)
- **Snapshot date**: 2026-12-26
- **Working directory**: `/tmp/opencode/is6-scrape/` only. No files outside this directory were modified; no git commits were made.
- **Raw source state**: PRTS 中文站 wikitext via API (`action=parse&prop=wikitext`, `action=query&list=allpages`, `action=query&prop=imageinfo`), browser-like headers (`User-Agent`, `Accept`, `Accept-Language`, `Referer: https://prts.wiki/`).

## 1. Final counts (validated against raw sources)

| Item | Count | Validation |
|---|---:|---|
| Theme key pages archived (`raw/pages/`) | 28 files | 18 discovered `岁的界园志异/...` subpages + `关卡一览/活动关卡` + 9 helper/template pages |
| Stage pages archived (`raw/stages/`) | 97 files | 1:1 with 97 linked `ISW-*` stage pages |
| Events | **63** | 62 main event-page events + 1 代理人 special event; matches PRTS `ISEvent` keys |
| Event scenes | **518** | 464 main + 54 代理人 |
| Event options | **801** | 732 main + 69 代理人 |
| Collectibles (`珍玩集册`) | **294** | IDs `001`–`294`, no gaps/duplicates; 294 raw `{{收藏品}}` blocks |
| 通宝 coins (`藏钱木盒`) | **106** | 106 raw `{{:岁的界园志异/通宝}}` blocks; 106 unique IDs |
| 通宝 品相 (qualities) | **10** | 锈色、存护、入幻、引光、巡游、相合、易变、易花、易厉、受引 |
| 通宝 币制 (coin types) | **3** | 花钱 / 衡钱 / 厉钱 |
| Stages | **97** | 36 一般/紧急 + 15 祸乱 + 16 险路恶敌 + 10 明烛试炼 + 4 狭路相逢 + 4 鸭爵与雇员 + 10 特殊挑战 + 2 坎诺特的挑战 |
| Stage enemy rows | **1,527** | 399 unique enemy names |
| Stage devices | **123** | 0–6 per stage (21 stages have no `关卡装置` template) |
| Endings | **5** | 20 story parts (4 per ending) |
| 岁时 (presences) | **12** | 子武…亥食; 4 level fields (朦胧/真切/入髓/醒觉) each |
| Squads | **19** | 26–30, 1,2,3,5,6,7,8,10, 31–36 |
| Regions | **10** | 2 岁兽残识 (今昔境/是非境) + 5 regular floors + 3 hidden regions |
| 深入探索 entries | **10** | 4 categories (春游/夏游/秋游/冬游) |
| 游览者 entries | **8** | 2025-07 左乐 → 2026-02 陈; 3 transcript parts each |
| Images downloaded | **514 / 514 ok** | 294 collectible icons, 106 coin icons, 97 stage maps, 5 ending CGs, 12 岁时 icons (31 MB) |

Event type breakdown: 不期而遇 25, 传说 14, 命运所指 4, 常乐 3, 杂疑 3, 故肆 2, 误入奇境 2, 狭路相逢 2, 先行一步 1, 失与得 1, 筹谋 1, 得偿所愿 1, 拾遗 1, 指点迷津 1, 安全的角落 1, 代理人 1.

Stage DLC labels: 基础 73, 内容拓展·I（无中生有）13, 内容拓展·II（落子无悔）11. `bullseye`（受【无墨长卷】强化）: `ISW-DF 天数将易`, `ISW-DF 往昔难忆`.

## 2. Files created

### Raw archive
- `raw/pages/` — 28 PRTS wikitext pages: main page, 事件一览, 事件一览/代理人, 珍玩集册, 藏钱木盒, 通宝, 通宝图标, 见字图册, 深入探索, 游览者列表, 易与, 诡意行商, 关卡敌人数量速查, 雕伥速查, 钱盒预览(+doc), 炎国干员速查, OST, 关卡一览/活动关卡, plus templates (`ISEvent`, `ISEvent/doc`, `ISEvent/scene`, `ISEvent/choose`, `收藏品`, `收藏品/角标`, `普通关卡信息`, `敌方情报`, `关卡装置`).
- `raw/pages_index.json` — requested title, bytes, local file.
- `raw/stages/` — all 97 stage wikitext pages.
- `raw/stages_index.json`, `raw/stage_titles.json`.
- `sources/main_*.wiki` — extracted main-page sections used for mechanics/nodes/region analysis.

### Structured JSON (`data/json/`, 17 files)
`meta.json`, `events.json`, `collectibles.json`, `coins.json`, `stages.json`, `endings.json`, `presences.json`, `regions.json`, `squads.json`, `deep_exploration.json`, `visitors.json`, `nodes.json`, `knowledge.json`, `merchants.json`, `quickcheck.json`, `enemies.json`, `systems.json` (composite of all theme systems).

### CSV (`data/csv/`, 19 files, UTF-8 with BOM)
`events.csv`, `event_options.csv`, `event_scenes.csv`, `collectibles.csv`, `coins.csv`, `coin_qualities.csv`, `stages.csv`, `stage_enemies.csv`, `stage_devices.csv`, `endings.csv`, `ending_steps.csv`, `ending_story_parts.csv`, `presences.csv`, `regions.csv`, `squads.csv`, `deep_exploration.csv`, `visitors.csv`, `nodes.csv`, `quickcheck.csv`.

### Readable docs (`docs/`, 8 files)
- `01_overview_mechanics.md` — theme overview, counts, core loop, PRTS mechanics text, regions/node types.
- `02_endings.md` — all 5 endings: conditions, boss, unlock steps, key items, 見字圖冊 story parts full text.
- `03_events.md` — all 63 events, every scene and every option/result/branch.
- `04_collectibles.md` — all 294 collectibles with effects/descriptions/conditions/badges.
- `05_stages.md` — all 97 stages: metadata, intel, enemy tables, devices.
- `06_systems.md` — 通宝/品相/币制, 岁时, 分队, 区域, 深入探索, 游览者+访谈, 古今学识.
- `07_quick_reference.md` — endings, enemy/diaochang quickcheck, presences, condition-locked collectibles, boss stages.
- `08_sources.md` — source URLs and archive inventory.

### Assets (`assets/images/`)
- `collectibles/{ID}.png` (294), `coins/{coinId}.png` (106), `stages/{stageId}.jpg` (97, resized max 1000 px JPEG), `endings/ending_{id}.jpg` (5, 900 px thumbs), `presences/{岁时}.png` (12).
- `manifest.json` — 514 records with `type`, `id`, `name`, `path`, `source_url`, `ok`, `message`.

### Scripts (`scripts/`)
`prts_api.py`, `wiki_utils.py`, `parse_collectibles.py`, `parse_coins.py`, `parse_events.py`, `parse_stages.py`, `parse_endings.py`, `parse_suishi.py`, `parse_systems.py`, `build_all.py`, `fetch_images.py`.

## 3. Source URLs used

Discovery:
- `https://prts.wiki/api.php?action=query&list=allpages&apprefix=岁的界园志异&aplimit=500&format=json&formatversion=2`

Key pages (`action=parse&page=...&prop=wikitext&redirects=1`):
- `https://prts.wiki/w/岁的界园志异`
- `https://prts.wiki/w/岁的界园志异/事件一览`
- `https://prts.wiki/w/岁的界园志异/事件一览/代理人`
- `https://prts.wiki/w/岁的界园志异/珍玩集册`
- `https://prts.wiki/w/岁的界园志异/藏钱木盒`
- `https://prts.wiki/w/岁的界园志异/见字图册`
- `https://prts.wiki/w/岁的界园志异/深入探索`
- `https://prts.wiki/w/岁的界园志异/游览者列表`
- `https://prts.wiki/w/岁的界园志异/易与`
- `https://prts.wiki/w/岁的界园志异/诡意行商`
- `https://prts.wiki/w/岁的界园志异/关卡敌人数量速查`
- `https://prts.wiki/w/岁的界园志异/雕伥速查`
- `https://prts.wiki/w/关卡一览/活动关卡` (section `==岁的界园志异==`, 97 `ISW-*` links)
- Each stage page `https://prts.wiki/w/ISW-...` (97 pages)
- Templates: `模板:ISEvent`, `模板:ISEvent/doc`, `模板:ISEvent/scene`, `模板:ISEvent/choose`, `模板:收藏品`, `模板:收藏品/角标`, `模板:普通关卡信息`, `模板:敌方情报`, `模板:关卡装置`

Images:
- Collectible icons: `https://torappu.prts.wiki/assets/roguelike_topic_itempic/{iconId}.png`
- Coin icons: `https://torappu.prts.wiki/assets/roguelike_topic_itempic/{coinId}.png`
- Stage maps: `https://torappu.prts.wiki/assets/map_preview/{stageId}.png` (resized to JPEG)
- Ending CGs: PRTS `File:Avg pic rogue 5 {47,48,50,60,64}.png` via `imageinfo`/`iiurlwidth=900` (media.prts.wiki thumb URLs)
- 岁时 icons: PRTS `File:集成战略 6 岁时 {name}.png` via `imageinfo` (media.prts.wiki)

## 4. Validation performed

- All 17 JSON files parse with Python `json.load`; all 19 CSVs parse with `csv.DictReader`.
- JSON ↔ CSV row counts match: events 63, event_options 801, event_scenes 518, collectibles 294, coins 106, stages 97, stage_enemies 1527, stage_devices 123, endings 5, presences 12, squads 19, regions 10, deep 10, visitors 8.
- Collectible IDs exactly `001`–`294`; 106 unique coin IDs; 97 unique stage IDs/titles; 5 ending IDs 1–5.
- All ending `key_collectibles` names exist in `collectibles.json`.
- All 514 manifest entries have `ok: true` and local files >100 bytes.
- Every stage has non-empty `id`, `image_path`, `image_url`; all 97 stage map files exist.
- Raw counts line up with parser output: 294 collectible blocks, 106 coin blocks, 97 stage wikitext files, 97 stage-list links, 12 岁时 icons/rows, 5 endings × 4 story parts, 62+1 event keys (464+54 scenes, 732+69 options).

## 5. Caveats / known gaps

1. **PRTS pages marked `{{编辑中}}`**: 事件一览, 珍玩集册, 藏钱木盒 etc. still show edit-in-progress banners; content can change later. The snapshot date is recorded in `meta.json`.
2. **Malformed wikitext repaired**: PRTS event `祠堂口` (`事件end1`) is missing `|选项=` before its second scene's `{{ISEvent/choose|desc|...}}`; `parse_events.py` inserts it so the desc option is captured. No raw file was modified.
3. **Legend/event variants**: PRTS notes same-name 不期而遇/传说 events can differ. They are kept as distinct events (e.g. `传讯` vs `传讯（传说版）`). Many 传说/常乐/杂疑/命运所指 events have no `floor=` in PRTS; `floors` is left empty instead of guessed. The standalone `事件spband` (代理人) is included as the 63rd event (`type: 代理人`); `meta.counts.events_main` = 62 if you want only the main event page.
4. **Stage enemy data is probabilistic**: `stage_enemies.csv`/`stages.json` preserve every `敌方情报` entry and PRTS `数量`/`数量下限`, plus stage-page sections (`简单`/`普通`/`困难`/`其他`/`假情报`). Some entries are 0/conditional info entries, not guaranteed spawns. Stages with multiple encounter sections (e.g. 夕江对擂) contain many alternative enemies rather than one fixed roster.
5. **Enemy count gap**: `ISW-DF 破岁阵祀` has no numeric `敌人数量` on PRTS (only a popup note about random lower/upper bounds); `enemy_count` is empty and `enemy_count_note` preserves the note.
6. **Quickcheck coverage**: PRTS `关卡敌人数量速查` only lists the 36 一般作战/紧急作战 stages (base table + `<请君入园·18>` extra-enemy table, both parsed separately). Special/DLC/boss stages are blank in `quickcheck_enemy_base`; use stage-page `enemy_count` and `enemies`. `雕伥速查` covers 63 stages.
7. **岁时 obscured rows**: The `秉烛岁谱` table contains placeholder `司岁台记录封缄` rows with `——————`; these are deliberately skipped. `辰■` has its name/awakened name obscured in PRTS (`承名为{{mdi|square}}`), so `awakened_name` is blank. `卯律` and `申铸` are parsed from their normal displayed rows.
8. **Text inconsistency in PRTS**: Main ending conditions use `小磨叽` in the avoid list, while the collectible name is `“小磨唧”`; `condition` preserves source text, `key_collectibles` uses the official collectible name.
9. **Subjective badge labels**: PRTS marks `bossdrop` / `seedreward` / `noshop` / `noyiyu` as community-statistics/speculative; badge labels are preserved verbatim from `模板:收藏品/角标`.
10. **Deep exploration rewards / stats**: Stats absent from a given entry table are empty strings; reward names/quantities come from `{{道具图标}}` templates. Text fields retain leading style artifacts only where the source table cell had inline style (cleaned where possible).
11. **古今学识 table**: `knowledge.json` provides stage summaries, all book names and readable plaintext; exact matrix row/column structure of the PRTS tables is flattened, not reconstructed as a cell grid.
12. **Merchant dialogue**: Dialogue lines are parsed from `<p>` cells grouped by rowspan category. `诡意行商` subcategories (欢迎/投资存款/余额提取/etc.) are captured; parent group `前瞻性投资系统` is not emitted as a separate category. Some category headers include line breaks as in source.
13. **DLC/update-history counts vs table counts**: PRTS update history mentions larger/approximate numbers (some with `？？`); counts in `meta.json` are derived from current pages/tables (97 stage pages, 294 collectibles, 106 coins) rather than the prose history.
14. **Image paths/source**: Maps are resized JPEGs (`max width 1000`, quality 82); icons/CGs/presences are original downloaded PNG/JPG bytes. Manifest `source_url` is the actual download URL; map original PNG URL is derivable from the stage `id` pattern.
15. **Not scraped in depth**: Full theme OST audio/links, 游园纪念 milestone reward table, 蚀刻章 showcase, all monthly 委托栏 entries, and raw rendered HTML snapshots were not included; main page wikitext containing these remains archived in `raw/pages/岁的界园志异.wiki`.
