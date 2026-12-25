# IS5 萨卡兹的无终奇语 / Sarkaz's Furnaceside Fables — Scrape Report

- Snapshot date: 2026-12-26 (CN PRTS Wiki)
- Theme: 集成战略 #5「萨卡兹的无终奇语」 / **Sarkaz's Furnaceside Fables**
- Working directory: `/tmp/opencode/is5-scrape/` (no files outside this directory were modified)
- Primary source: PRTS Wiki Chinese (`https://prts.wiki/api.php`, `action=parse` wikitext + rendered HTML; `action=query`)
- Validation: `python3 scripts/validate.py` → **0 errors, 0 warnings** (full log in `validate.log`)

## Counts

| Item | Count | Notes |
|---|---:|---|
| Archived PRTS pages (wikitext + HTML) | 14 + 14 | theme main + 12 subpages + 关卡一览/活动关卡 |
| Archived stage pages (wikitext) | 77 | all stage pages with a valid PRTS page |
| Stage list entries | 78 | 77 with pages + 1 invalid/missing hidden stage `(ISW-DF_%3F%3F%3F)` |
| Events (ISEvent blocks) | 50 | 34 不期而遇, 4 命运所指, 3 兴致盎然, 3 狭路相逢, 先行一步 1, 失与得 1, 得偿所愿 1, 思维边界 1, 安全的角落 1, ？？？ 1 |
| Event scenes / branches | 236 | matches raw `ISEvent/scene` count |
| Event options | 263 | matches raw `ISEvent/choose` count |
| Collectibles | 296 | IDs 001–296, no gaps; 10 categories: 多元奇物 20, 生存助力 38, 斗争之物 85, 专业工具 43, 巧用收藏 54, 支援道具 6, 叙事珍奇 11, 泰拉之密 13, 遭诅古物 5, 尘封遗物 21 |
| Collectible rarity | 0: 106 / 1: 97 / 2: 93 | PRTS 稀有度 0/1/2 (普通/稀有/贵重) |
| Thoughts (思绪) | 54 | 遗愿 22, 灵感 31, 构想 1 |
| Stages by category | 78 | 一般作战/紧急作战 43, 险路恶敌 22, 鸭爵与雇员 5, 狭路相逢 4, 特殊挑战 2, 坎诺特的挑战 2 |
| Stage expansion tags | base 56 / Ⅰ 15 / Ⅱ 7 | from table `[Ⅰ]`/`[Ⅱ]` markers |
| Endings | 5 + 1 | 憧憬未来 / 双王记 / 天使之城 / 遁入阇那 / 无瑕之日 + hidden death branch 无迹可寻 |
| Squads | 17 | 含内容拓展Ⅰ/Ⅱ追加分队 |
| Difficulties | 19 | 直面魂灵 0 ~ 直面魂灵·18 |
| Regions | 8 + 1 诡谲断章 | 熔魂之始, 锻铁根须, 灰铸迷城, 或然歧域, 虚实疆界, 辉光天顶, 逍遥兰若, 无终安息 + special 诡谲断章 |
| Eras | 9 | 天灾, 魔王, 苦难, 金融, 奇观, 拥挤, 哲学, 繁荣, 悖论 |
| Event nodes | 14 | includes 去伪存真/狭路相逢/诡意行商/失与得/先行一步/思维边界 |
| Fixed crafting recipes | 14 | 3 ending-related collectible recipes + 11 thought recipes |
| Monthly narrators | 8 | 2024-07 ~ 2025-02 |
| Deep exploration entries | 12 | 4 chapters, 内容拓展Ⅲ (2025-03-07) |
| Image files downloaded | 442 / 443 manifest entries | 296 collectible icons, 54 thought icons, 77 stage maps, 5 ending CGs, 9 era icons, 1 theme banner; only missing = invalid hidden stage |

## Files created

### Raw archives
- `raw/templates/*.wiki` — 14 PRTS pages wikitext:
  - `萨卡兹的无终奇语.wiki` (main page: mechanics, squads, difficulty, regions, endings, nodes, impression rebuild, updates, narrators summary)
  - `萨卡兹的无终奇语__事件一览.wiki`
  - `萨卡兹的无终奇语__想象实体图鉴.wiki` (collectibles 001–296)
  - `萨卡兹的无终奇语__佚散思维辑录.wiki` (thoughts)
  - `萨卡兹的无终奇语__巫仪档案库.wiki` (endings/story, eras, lore archive)
  - `萨卡兹的无终奇语__讲述者列表.wiki`
  - `萨卡兹的无终奇语__深入探索.wiki`
  - `萨卡兹的无终奇语__诡意行商.wiki`
  - `萨卡兹的无终奇语__关卡敌人数量速查.wiki`
  - `萨卡兹的无终奇语__年代之刺速查.wiki`
  - `萨卡兹的无终奇语__思绪.wiki`
  - `萨卡兹的无终奇语__思绪图标.wiki`
  - `萨卡兹的无终奇语OST.wiki`
  - `关卡一览__活动关卡.wiki` (IS5 section parsed for stage categories/floors/角标)
- `raw/html/*.html` — rendered HTML for the same 14 pages
- `raw/raw_stages/*.wiki` — 77 stage page wikitexts
- `raw/stage_titles.json` — ordered 78 stage list links
- `sources` links are also embedded in `data/json/meta.json` → `sources`

### Structured data — `data/json/` (19 files)
- `meta.json` — CN/EN names, subtitle, dates, status, unlock, expansions, update log, counts, sources, theme image
- `events.json` — 50 events (key, title, type, floors, description, notes, full `scenes[]`, `options[]`, `outcomes[]`, `scene_count`, `option_count`)
- `collectibles.json` — 296 collectibles (id, name, category, iconId, rarity, price, badges, effect, description, condition, acquisition, acquisition_method, note, image_path, image_url)
- `thoughts.json` — 54 thoughts (id/name, category, rarity, item_rarity, load, price, effect, description, condition, acquisition, note, badges, image_path, image_url)
- `stages.json` — 78 stage entries (title, name, code, id, category, floor, expansion, challenge, rolling_ancestor_variant, normal info, emergency info, enemy_groups, enemies, devices, summon_sequences, era/quickcheck, image path); 1 placeholder marked `missing_source_page: true`
- `endings.json` — 5 numbered endings + hidden death branch, conditions, bosses, boss stages, unlock steps, archive story parts, CG paths
- `eras.json` — 9 eras with effects by phase, quote, duration, notes, icon path
- `systems.json` — structured mechanics summary (initial state, modes, difficulty system, thought/load rules, era rules, impression rebuild, refresh rules, crafting, investment rewards, squads, monthly narrators, deep exploration, regions, endings overview, updates, hypothesis records)
- `regions.json` — regions with layout, node length/max branches, notes, lose/ending entries, ending unlock blocks, raw clean text
- `squads.json`, `difficulties.json`, `nodes.json`, `impression.json`, `crafting.json`, `initial_state.json`, `narrators.json`, `deep_exploration.json`, `updates.json`, `quickcheck.json`

### CSV — `data/csv/` (17 files)
`events.csv`, `event_options.csv`, `event_scenes.csv`, `collectibles.csv`, `thoughts.csv`, `stages.csv`, `stage_enemies.csv`, `stage_devices.csv`, `stage_emergency.csv`, `endings.csv`, `squads.csv`, `difficulties.csv`, `narrators.csv`, `deep_exploration.csv`, `eras.csv`, `crafting.csv`, `nodes.csv`.

### Docs — `docs/` (9 Markdown files)
- `01_overview.md` — theme overview, counts, expansions, folder map, badge/field conventions
- `02_mechanics.md` — initial state, modes, difficulty table, squads, thought/load system, eras, nodes, impression rebuild, crafting, investment, hypothesis records, mechanic adjustments
- `03_endings.md` — 5 endings + hidden branch: conditions, bosses, unlock steps, archive story parts, CG paths
- `04_events.md` — all 50 events: every scene text and every option/result/requirement/branch
- `05_collectibles.md` — all 296 collectibles in tables grouped by category
- `06_thoughts.md` — all 54 thoughts grouped by 遗愿/灵感/构想
- `07_stages.md` — all 78 stages: info, emergency intel, enemy groups, devices, map preview path, quick checks
- `08_quick_reference.md` — endings, recipes, eras, stages table, collectible/thought/squad/narrator lookup lists
- `09_narrators_and_deep_exploration.md` — monthly narrators and 12 deep exploration entries

### Images — `assets/images/` (442 images + `manifest.json`)
- `collectibles/001.png` … `296.png` — 296 icons from `https://torappu.prts.wiki/assets/roguelike_topic_itempic/{iconId}.png`
- `thoughts/{name}.png` — 54 icons via PRTS `File:思绪_{name}.png` imageinfo 150px thumbs
- `stages/{stage_id}.jpg` — 77 map previews from `https://torappu.prts.wiki/assets/map_preview/{id}.png`, resized to max width 1000 JPEG
- `endings/ending_01.jpg` … `ending_05.jpg` — 5 ending CGs via `media.prts.wiki` 900px thumbs, converted to JPEG
- `eras/era_1.png` … `era_9.png` — 9 era icons via PRTS imageinfo
- `theme/banner.jpg` — theme banner via `media.prts.wiki` 900px thumb
- `manifest.json` — one record per asset with `type`, `id`, `name`, `path`, `source_url`, `ok`, `message` (442 ok, 1 fail: invalid hidden stage map)
- JSON records also carry `image_path` / `image_url` for items.

### Scripts — `scripts/`
- `fetch_pages.py` (main pages wikitext + HTML), `fetch_stages.py` (stage pages)
- `parse_templates.py`, `parse_all.py` (copied/adapted from IS7 reference)
- `build_data.py` (events/collectibles/thoughts/stages/etc), `build_extras.py` (eras/endings/meta/systems/updates)
- `attach_images.py`, `build_csv.py`, `build_docs.py`
- `fetch_images.py`, `validate.py`

## Source URLs used

Primary pages (`https://prts.wiki/w/<title>`):
- `萨卡兹的无终奇语`
- `萨卡兹的无终奇语/事件一览`
- `萨卡兹的无终奇语/想象实体图鉴`
- `萨卡兹的无终奇语/佚散思维辑录`
- `萨卡兹的无终奇语/巫仪档案库`
- `萨卡兹的无终奇语/讲述者列表`
- `萨卡兹的无终奇语/深入探索`
- `萨卡兹的无终奇语/诡意行商`
- `萨卡兹的无终奇语/关卡敌人数量速查`
- `萨卡兹的无终奇语/年代之刺速查`
- `萨卡兹的无终奇语/思绪`
- `萨卡兹的无终奇语/思绪图标`
- `萨卡兹的无终奇语OST`
- `关卡一览/活动关卡`
- 77 stage pages: `ISW-NO …` (56), `ISW-DF …` (12 valid pages: 紧急授课, 紧急授课(阿纳萨羯磨), 朝谒, 朝谒(阿纳萨羯磨), 思维矫正, 思维矫正(阿纳萨羯磨), 魂灵朝谒, 魂灵朝谒(阿纳萨羯磨), 时光凯旋, 圣城, 授法, 不容拒绝), `ISW-SP …` (9)

API endpoints:
- `https://prts.wiki/api.php?action=parse&page=<title>&prop=wikitext|text&format=json&formatversion=2`
- `https://prts.wiki/api.php?action=query&list=allpages&apprefix=萨卡兹的无终奇语`
- `https://prts.wiki/api.php?action=query&titles=File:...&prop=imageinfo&iiprop=url|size&iiurlwidth=...`
- Asset hosts: `https://torappu.prts.wiki`, `https://media.prts.wiki`
- Official theme page link recorded in meta: `https://ak.hypergryph.com/is/furnacesidefables`; PV `https://www.bilibili.com/video/BV1hS421R74X`

## Validation

`python3 scripts/validate.py` checks:
- all 19 JSON files parse;
- event raw counts equal JSON: 50 keys / 236 scenes / 263 options;
- collectible IDs are exactly `001`–`296` with no duplicates and no missing descriptions;
- thoughts raw count = JSON 54 (22/31/1);
- stage titles/order equal raw `stage_titles.json` (78), 77 stage wikitext pages, 77 unique IDs, every parsed stage has at least one enemy entry;
- CSV record counts equal expected counts (using `csv.reader`, including embedded newlines);
- 5 numbered endings + 1 hidden branch with unlock steps and bosses.

Result: **ERRORS: 0, WARNINGS: 0** (`validate.log`).

## Caveats / known gaps

1. **Invalid hidden stage page `(ISW-DF_%3F%3F%3F)`**: PRTS stage list links `[[(ISW-DF_%3F%3F%3F)|…]]`, but the MediaWiki API reports `invalidtitle` for the `%3F` characters / missing page. It is kept as the 78th stage placeholder with `missing_source_page: true`; no map, enemy list, or info exists. Its context (hidden `无终安息` 诡谲断章 death branch, only enemy “阿米娅”，炉芯终曲) comes from the main page region prose and events `事件egg1` (`消失——`).
2. **Event type inference**: PRTS only sets `etype` on some first scenes. Types for the remaining blocks are inferred from key prefix: `res/normal/bat/rec/relic/pick/fin2-4/spring → 不期而遇`, `sala → 狭路相逢`, `ent → 兴致盎然`, `scout → 先行一步`, `sacrifice → 失与得`, `chest → 得偿所愿`, `nportal → 思维边界`, `rest → 安全的角落`, `fin1/end1/eportal1/end2 → 命运所指`, `egg1 → ？？？`. In particular `事件spring` (温暖余韵) has no explicit type in source.
3. **Event branching**: scenes/options preserve PRTS order and original `dest` integers. Some PRTS events have multiple scenes with identical labels (e.g. many `结束` scenes, multi-stage 安全的角落/失与得/尾页), so `dest` should be interpreted as 1-based scene index within the block; no attempt was made to normalize repeated labels into a graph.
4. **Endings story prose**: `endings.json` includes story part numbers, titles and unlock/trigger requirements, but not the full narrative text; the full prose is preserved in `raw/templates/萨卡兹的无终奇语__巫仪档案库.wiki`. Same for 遐想交织录/虚构展览/灵视旋律 lore.
5. **Not fully structured into per-item JSON** (raw archived, summarized where noted): 历史重构 full node tree & costs (summary only in `systems.json`), 假说辑录 per-level reward list (summary + level caps in `systems.json`), 本月委托栏 full random commission table (narration rewards parsed separately), 诡意行商 full dialogue table, 印象重建 para text beyond table parsing. These remain in the archived wikitext.
6. **Stage enemies**: stage pages with multiple enemy groups (简单/普通/困难/其他 for 以血还血/善恶同道/石心双子/轻舟共渡; 普通作战/紧急作战 for 信号灯) have grouped `enemy_groups`; flat `enemies` keeps a `group` tag. `数量` values are copied as source strings (including ranges/`0` slot entries).
7. **Stage expansion tags / floors**: `[Ⅰ]`/`[Ⅱ]` expansion flags are parsed from the stage-list display line where the stage appears; a line can be tagged even if the stage is an upgraded variant (e.g. 阿纳萨羯磨 variants). Floors for 鸭爵与雇员/狭路相逢/特殊挑战/坎诺特挑战 are blank because the source table has no floor icons for those sub-tables.
8. **Deep exploration 1-1**: source heading is the reversed joke text `语奇终无 1-1#` and its initial state table uses RTL/`&#8238;` markers; kept as-is in `deep_exploration.json` / docs.
9. **Narrator 2025-02**: operator is `阿米娅(医疗)` (医疗升变状态), parsed from avatar link.
10. **Images**: 77/78 stage maps; only invalid hidden stage lacks a map. Map previews and ending CGs were resized/converted to JPEG to keep the bundle small; original URLs remain in `manifest.json` (`source_url`). Collectible/thought icons are PNGs. All downloads succeeded on retry; 442/443 manifest entries `ok: true`.

## Reproduce

```bash
cd /tmp/opencode/is5-scrape
python3 scripts/fetch_pages.py
python3 scripts/fetch_stages.py
python3 scripts/build_data.py
python3 scripts/build_extras.py
python3 scripts/attach_images.py
python3 scripts/build_csv.py
python3 scripts/build_docs.py
python3 scripts/fetch_images.py
python3 scripts/validate.py
```
