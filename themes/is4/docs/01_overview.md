# IS4 探索者的银凇止境 / Expeditioner's Joklumarkar — Overview

> Offline reference compiled from PRTS Wiki Chinese (prts.wiki). All raw wikitext is archived in `raw/`, structured data in `data/json/` and `data/csv/`.

## Identity

- **Theme**: Integrated Strategies #4 — 集成战略「探索者的银凇止境」
- **English**: Expeditioner's Joklumarkar (EXPEDITIONER'S JǪKLUMARKAR)
- **CN run**: 2023-07-13 16:00:00 → 2024-03-01 03:59:59
- **Unlock condition**: 通关主线关卡 3-8 (通关主线关卡3-8)
- **Status**: 已完结 (completed; still playable, some content offline)
- **Primary source**: PRTS Wiki Chinese — `https://prts.wiki/api.php` (action=parse, prop=wikitext)

## Dataset counts

| Dataset | Count | Breakdown |
|---|---:|---|
| Events | 44 | 不期而遇: 37, 命运所指: 1, 得偿所愿: 1, 安全的角落: 1, 兴致盎然: 1, 失与得: 1, 先行一步: 1, 树篱之途: 1 |
| Collectibles | 263 | 多元奇物: 18, 生存助力: 33, 斗争之物: 93, 专业工具: 41, 巧用收藏: 28, 支援道具: 6, 调查装备: 6, 叙事珍奇: 3, 泰拉之密: 8, 尘封遗物: 27 |
| Stages | 63 | 一般作战/紧急作战: 36, 险路恶敌: 14, 鸭爵与雇员: 4, 特殊挑战: 7, 坎诺特的挑战: 2 |
| Endings | 4 (+1 deep investigation) | 越过群山 / 直至冬夜降临 / 自深处的一瞥 / 终始 / 短暂光芒 (深入调查) |
| Foldartal (密文板) | 47 | 布局: 21, 本因: 22, 修辞: 4 |
| Collapse paradigms | 20 | 10 category groups (base + advanced) |
| Regions / floors | 8 | 7 standard floors + 深埋迷境 hidden region |
| Squads (分队) | 13 | regular mode squads |
| Expeditioner profiles (探索者档案) | 8 | monthly special squads |
| Deep investigation entries (深入调查) | 13 | 4 categories |

## Directory map

- `raw/` — archived PRTS wikitext (key pages + all 63 stage pages + 关卡一览/活动关卡)
- `data/json/` — `meta.json`, `events.json`, `collectibles.json`, `stages.json`, `endings.json`, `endings_extra.json`, `foldartal.json`, `collapse_paradigms.json`, `regions.json`, `squads.json`, `expeditioner_profiles.json`, `deep_investigation.json`, `trader_dialogue.json`
- `data/csv/` — flat exports: `events.csv`, `events_options.csv`, `collectibles.csv`, `stages.csv`, `stages_enemies.csv`, `endings.csv`, `foldartal.csv`, `collapse_paradigms.csv`, `regions.csv`, `squads.csv`
- `docs/` — readable references (this file, mechanics, endings, events, collectibles, stages, foldartal & collapse, quick reference)
- `assets/images/` — downloaded icons/maps/CGs + `manifest.json`

## Theme systems at a glance

- **抗干扰指数 (Anti-interference Index)** — scouting resource; controls how much of the node map is visible; can be spent to move sideways or enter the hidden region.
- **坍缩值 / 坍缩等级 / 坍缩范式 (Collapse Value / Level / Paradigms)** — accumulating collapse triggers stacking negative modifiers; 20 paradigms in 10 base/advanced pairs (2 hidden groups).
- **密文板 (Foldartal)** — 47 rune boards: 21 布局 (layout) + 22 本因 (cause) + 4 修辞 (rhetoric); pair a layout with a cause to declare, reducing collapse by 1 and altering nodes/battles; same-colour pairs trigger 协语.
- **远见 (Foresight)** — Cyclops gift each new floor; below collapse level 3 grants a foldartal, at 3+ reveals the next collapse paradigm.
- **区域 (Regions)** — 7 standard floors (初霜湖泽 → 密静林地 → 昧明冻土 → 积冰岩骸 → 无瑕花园 → 远见之构 → 永恒之尘) + hidden 深埋迷境.
- **Meta progression** — 科考记录 (level/rewards), 文化比较 (permanent upgrades using 理性视阈), 探索者档案 (monthly operator squads), 深入调查 (deep investigation mode), 前瞻性投资 (Rogue Trader investment).
- **Other** — 宝箱/尖刺宝箱/巨壳藤蔓, 护盾值, 命运所指, 失与得, 先行一步, 树篱之途, 安全的角落, 兴致盎然, 得偿所愿, 诡意行商.

## Sources

All pages fetched via `https://prts.wiki/api.php?action=parse&prop=wikitext&format=json&formatversion=2` with browser-like headers and `Referer: https://prts.wiki/`.
See `meta.json` → `sources` for the full page list and `REPORT.md` for caveats.
