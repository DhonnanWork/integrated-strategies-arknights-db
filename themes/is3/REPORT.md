# IS3「水月与深蓝之树 / Mizuki & Caerula Arbor」抓取报告

抓取日期：2026-12-25 / 2026-12-26（Asia/Jakarta 环境日期）。
工作目录：`/tmp/opencode/is3-scrape/`。未修改参考 IS7 数据库或任何其他 IS 文件夹；无 git 提交。

## 1. 最终计数

| 数据 | 数量 | 校验方式 |
|---|---:|---|
| 事件 | 53 | PRTS `水月与深蓝之树/事件一览` 中 `ISEvent` 顶层 `事件N=` 键 53 个 |
| 事件场景 | 210 | 与原始 wikitext `{{ISEvent/scene` 出现次数 210 一致 |
| 事件选项（全部场景） | 266 | 与原始 wikitext `{{ISEvent/choose` 出现次数 266 一致 |
| 事件选项（仅首场景） | 138 | 事件一览首屏可选项；其余 128 为结果分支后续选项/提示行 |
| 收藏品 | 262 | `生物制品陈设` 中带 ID 的 `{{收藏品}}` 模板 262 个，编号 No.001–No.262 无重复无缺号 |
| 收藏品分组 | 生存助力40 / 斗争之物92 / 专业工具44 / 巧用收藏32 / 支援道具6 / 遭诅古物7 / 叙事珍奇5 / 泰拉之密11 / 尘封遗物25 | 按模板所在 `==...==` 分组统计 |
| 关卡 | 60 | `关卡一览/活动关卡#水月与深蓝之树` 表格链接 60 个；60 个关卡页全部抓取 |
| — 一般作战/紧急作战 | 37 | 含 5 个内容拓展Ⅱ新增（互助、饥渴、瞻前顾后、铳与秩序、余烬方阵） |
| — 险路恶敌 | 13 | 含 1 个内容拓展Ⅱ新增（ISW-DF 人之光辉） |
| — 鸭爵与雇员 | 5 | ISW-DU |
| — 特殊挑战 | 3 | ISW-SP：真相、狂信如火、“喜”从箱来 |
| — 坎诺特的挑战 | 2 | ISW-SP：竭泽而渔、图穷匕见 |
| 带紧急作战信息的关卡 | 37 | 37 个一般作战关卡均有 `突袭关卡信息` |
| 带装置信息的关卡 | 18 | `关卡装置` 模板 |
| 关卡敌人条目 | 523 | 各关卡 `敌方情报` 条目合计 |
| 去重敌人 | 202 | 按中文名去重 |
| 结局 | 4 | 主页面 `RO2-END-1..4`；每个结局附 3 段刻时碑林剧情 |
| 区域 | 7 | 5 常规 + 幽海丛林 + 绀碧摇篮 |
| 难度 | 20 | 浪静风平 + 波涛迭起·0–18 |
| 探索分队 | 13 | 含内容拓展Ⅱ新增 3 个分队（心胜于物/物尽其用/以人为本） |
| 符号认知 | 启示7、基础排异4、组合排异6、大群呼唤8 | 深蓝记录仪；另深入探索 启示+8（含普通慷慨重复项）、排异+4 |
| 深入探索条目 | 12 | Set 1–3 各 4 条 |
| 追忆映射 | 8 期 | 每月 1 期，每期 3 段追忆剧情 |
| 生态谱系奖励等级 | 170 | `活动里程碑2` 模板 170 个 |
| 图片 | 363 | 全部下载成功（ok=true） |

## 2. 创建的文件

### `raw/`（PRTS 原始归档，140 个文件 = 10 个顶层 wikitext/节选文件 + 60 个关卡 wikitext + 69 个渲染 HTML + 1 个 JSON，约 11 MB）
- `水月与深蓝之树.wiki`（主页面，109 KB）
- `水月与深蓝之树__事件一览.wiki`（50 KB）
- `水月与深蓝之树__生物制品陈设.wiki`（63 KB）
- `水月与深蓝之树__深蓝记录仪.wiki`（86 KB）
- `水月与深蓝之树__深入探索.wiki`（28 KB）
- `水月与深蓝之树__追忆映射.wiki`（18 KB）
- `水月与深蓝之树__关卡敌人数量速查.wiki`、`水月与深蓝之树__诡意行商.wiki`
- `关卡一览__活动关卡.wiki`（整页 250 KB）与 `stage_list_is3.wiki`（IS3 节选）
- `stages/*.wiki`（60 个关卡页 wikitext）
- `html/`（9 个主题/列表页面的渲染 HTML + 60 个关卡页渲染 HTML = 69 个，用于发现图片 URL/核对结构）
- `stage_titles.json`（60 个关卡标题列表）
- 另：`水月与深蓝之树/事件一览` 等页面通过 `action=parse&prop=wikitext|text` 抓取，请求头为完整浏览器头（User-Agent/Accept/Accept-Language/Referer `https://prts.wiki/`）。

### `data/json/`（14 个 JSON，全部通过 `json.load` 校验）
| 文件 | 内容 |
|---|---|
| `meta.json` | CN/EN 名、副标题、上线/结束/最终更新时间、解锁条件、来源列表、全部计数 |
| `events.json` | 53 事件：key/number/title/type/floors/description/notes；`options`（首场景）与 `outcomes`；完整 `scenes[]` 图（每场景 text/options/dest→dest_index/dest_scene）；首场景 raw |
| `collectibles.json` | 262 收藏品：id/name/iconId/rarity/rarity_label/price/group/effect/description/condition/acquisition/notes/badges/image_path/image_url/raw |
| `stages.json` | 60 关卡：title/code/name/id/category/floor/dlc/normal/emergency[]/enemies[]/devices[]/intel/desc/image_path/image_url/prts_url |
| `enemies.json` | 202 去重敌人：name/stages[]/max_count/min_occurs[]/levels[] |
| `endings.json` | 4 结局：name/name_en/function/boss/boss_stage/boss_enemy/condition/unlock_steps[]/flavor/key_collectibles[]/prerequisite_endings[]/prts_route_text/story_parts[].text/image_path/image_url |
| `symbols.json` | `inspirations`7 / `rejections_base`4 / `rejections_combo`6（含 components）/ `calls`8 / `inspirations_plus`8 / `rejections_plus`4 |
| `deep_exploration.json` | 12 条目：set/id/title/quote/initial_stats/target/recruit/initial_collectibles/squads/special_environment/rewards |
| `monthly_mappings.json` | 8 期追忆映射：title/quote/operator/initial_stats/initial_collectible/squads/vouchers/mission/rewards/memory_parts[]/memory_record |
| `regions.json` | 7 区域：floor/description/node_length/max_branches/node_layout/lose_text/is_hidden/entry_route |
| `difficulty.json` | 20 难度：name/subtitle/level/condition/enemy_difficulty（17/18 另含 enemy_difficulty_upgrade）/score_multiplier |
| `squads.json` | 13 分队：name/image/effect/unlock |
| `ecology_rewards.json` | Lv.1–170：level/exp_per_level/item/quantity |
| `mechanics.json` | 初始状态值、掷骰检定表、8 项开局行动奖励、4 种招募组合、主题更新记录、核心机制说明 |

### `data/csv/`（16 个 CSV）
`collectibles.csv`(262)、`stages.csv`(60)、`stage_enemies.csv`(523)、`stages_emergency.csv`(37)、`events.csv`(53)、`event_options.csv`(266)、`event_scenes.csv`(210)、`endings.csv`(4)、`enemies.csv`(202)、`symbols.csv`(37)、`deep_exploration.csv`(12)、`monthly_mappings.csv`(8)、`regions.csv`(7)、`difficulty.csv`(20)、`squads.csv`(13)、`ecology_rewards.csv`(170)。

### `docs/`（8 个可读 Markdown）
- `01_overview.md`：主题总览、数据规模、特色、区域、结局速览、导航、来源
- `02_mechanics.md`：初始值、20 难度表、掷骰检定表、13 分队、开局奖励、招募组合、更新记录、区域节点、指挥等级
- `03_endings.md`：4 结局条件/Boss/解锁步骤/PRTS 路线原文/剧情分段
- `04_events.md`：53 事件 × 210 场景全部文本、选项、结果与 dest 跳转（1862 行）
- `05_collectibles.md`：262 收藏品分组全表（效果/条件/获取/角标）
- `06_stages.md`：60 关卡总表 + 逐关详情（普通/紧急/情报/敌人/装置/地图）+ 敌人索引
- `07_quick_reference.md`：速查答案、关键收藏品、易错点、文件清单、jq 示例
- `08_symbols_and_deep_exploration.md`：启示/排异/回呼全效果、深入探索 12 条、追忆映射 8 期、生态谱系 170 级

### `assets/images/`（363 张图片 + `manifest.json`，约 15 MB）
- `collectibles/<ID>.png`：262 张收藏品图标，来源 `https://torappu.prts.wiki/assets/roguelike_topic_itempic/<iconId>.png`
- `stages/<stage_id>.jpg`：60 张关卡地图预览（原 PNG 经 PIL 缩放到宽 ≤1000、JPEG q=82），来源 `https://torappu.prts.wiki/assets/map_preview/<stage_id>.png`
- `endings/ending_<1-4>.jpg`：4 张结局 CG（PRTS imageinfo 900px thumb，转 JPEG），来源如 `https://media.prts.wiki/thumb/8/8a/Avg_pic_rogue_2_48.png/900px-Avg_pic_rogue_2_48.png`
- `symbols/<symbol_id>.png`：37 张符号图标（启示/排异/回响/启示+/排异+），由 PRTS `action=query&prop=imageinfo` 解析 `文件:集成战略 3 ...png` 得到
- `manifest.json`：每项含 `type`（collectible/stage/ending/symbol）、`id`、`name`、`path`（相对工作目录）、`source_url`、`ok`、`message`；363/363 成功。
- 结构化 JSON 中对应实体已写入 `image_path` / `image_url`。

### 工具脚本（均在 `/tmp/opencode/is3-scrape/`）
- `fetch_pages.py`：PRTS API 抓取（`action=parse&prop=wikitext|text`）+ 原始页/HTML 保存
- `parse_templates.py`、`parse_all.py`：参考自 IS7 `_tools/` 的模板解析器（已复制到本目录避免改动原库）
- `parse_is3.py`：清理器与收藏品/关卡/事件解析
- `parse_extra.py`：符号表、深入探索、追忆映射、区域、难度、分队、生态谱系、结局路线解析
- `build_data.py`：生成 `data/json` 与 `data/csv`
- `build_docs.py`：生成 `docs/*.md`
- `fetch_images.py`：下载全部图片并写 `assets/images/manifest.json`

## 3. 使用的来源 URL

- `https://prts.wiki/api.php`（`action=parse&prop=wikitext|text|displaytitle&redirects=1`；`action=query&list=allpages&apprefix=水月与深蓝之树`；`action=query&prop=imageinfo`）
- 主页面：`https://prts.wiki/w/水月与深蓝之树`
- 子页面：
  - `https://prts.wiki/w/水月与深蓝之树/事件一览`
  - `https://prts.wiki/w/水月与深蓝之树/生物制品陈设`
  - `https://prts.wiki/w/水月与深蓝之树/深入探索`
  - `https://prts.wiki/w/水月与深蓝之树/追忆映射`
  - `https://prts.wiki/w/水月与深蓝之树/关卡敌人数量速查`
  - `https://prts.wiki/w/水月与深蓝之树/诡意行商`
  - `https://prts.wiki/w/水月与深蓝之树/深蓝记录仪`（刻时碑林剧情、符号认知空间、万象追忆录）
  - `https://prts.wiki/w/水月与深蓝之树OST`（由前缀发现，未单独入库）
- 关卡列表节：`https://prts.wiki/w/关卡一览/活动关卡#水月与深蓝之树`
- 60 个关卡页：`https://prts.wiki/w/<关卡标题>`（空格替换为下划线，如 `ISW-NO_蓄水池`、`ISW-DF_人之光辉`、`ISW-DU_犹豫不决`、`ISW-SP_真相`）
- 图片：`https://torappu.prts.wiki/assets/roguelike_topic_itempic/...`、`https://torappu.prts.wiki/assets/map_preview/...`、`https://media.prts.wiki/thumb/...`

## 4. 已知缺口 / 注意事项

1. **隐藏/特殊事件类型**：`事件一览` 中事件 33–46（藏宝港湾、宝箱之舞、狗眼婆娑、鸭力测试、打发时间、工作热情？、商业帝国？、狂徒妄念、骑士仍在、开端、深蓝之心、赞歌、深蓝仪式、升华）模板未写 `etype`，本库按默认归为“不期而遇”；其出现条件/层级见模板 `floor`（部分无 floor，如安全屋等特殊节点事件）。`事件一览` 原文中事件 33–39 与鸭爵/雇员及藏宝港湾相关，部分为达成条件才出现的特殊事件。
2. **事件提示行**：`mode=desc` / `mode=guide` 的条目是 PRTS 模板中的信息提示（无实际选项文本），已在 JSON 中保留为 `label=""` 的选项对象，文档中标注为“提示/特殊选项”。部分 `dest` 指向自身（`dest=0`）或循环（如现买现印 `dest=1` 回“投入硬币”），JSON 同时给出 `dest` 与 `dest_index`/`dest_scene`。
3. **收藏品价格**：262 个收藏品中 227 个有售价、35 个无 `售价` 字段（JSON 中为空字符串 `""`）；PRTS 提示“显示的售价仅为 PRTS 根据收藏品稀有度推断的理论售价，实际部分收藏品不会在诡意行商出售”。`rarity` 0/1/2 对应低/中/高（8/12/16 源石锭推断售价）。
4. **结局 1 路线原文**：主页面“区域”节没有单独的结局 1 “进入方式”块（结局 1 为默认结局）；其条件与说明来自主页面“结局”表与最终关卡信息，已手写整理进 `endings.json` 的 `unlock_steps`。结局 2–4 与隐藏层绀碧摇篮附清洗后的 PRTS 路线原文 `prts_route_text`。
5. **难度 17/18 敌人难度**：PRTS 原表在敌人难度单元格中分两行显示（+20 与 +25 / +30，用于区分科技/强化状态）。JSON `enemy_difficulty` 取基础 `+20`，强化值另存 `enemy_difficulty_upgrade`（`+25` / `+30`）；文档中同时展示。
6. **深入探索初始状态值**：为 PRTS 页面所列“不计初始收藏品、固定分队与认知塑造影响”的初始值；`special_environment` 已清洗 HTML/style 前缀；`rewards` 仅解析道具名称与数量，未展开图标。
7. **追忆映射**：8 期（2022-09/10 至 2023-05），2022-09/10 合并为一期；每期“万象追忆录”已解析为 3 段 `memory_parts`（含解锁条件、引言、正文），并拼接为 `memory_record` 纯文本。初始招募券随机池按页面列出的职业解析（2023-05 水月为全 8 职业）。
8. **生态谱系**：仅解析 170 级每级的升级所需经验与奖励道具/数量；阶段特殊奖励（如 Lv65 干员海沫、Lv80 家具包、Lv95 水月时装等）未单独结构化，可在 `raw/水月与深蓝之树.wiki` 的 `==生态谱系==` 节查阅。
9. **认知塑造**：主页面“认知塑造”节仅含节点树图片与合计加成表，未逐节点结构化；`mechanics.json` 记录了相关机制说明与“以人为本分队”指挥等级上限等要点。
10. **立绘/剧情 CG**：仅下载 4 张结局 CG、收藏品图标、关卡地图与符号图标；未下载干员立绘、敌人立绘、主题图、蚀刻章、家具、音乐等资源。结局剧情文本已收入 `endings.json`（`story_parts[].text`），但文档中只列分段标题与解锁条件（避免剧透与篇幅膨胀）。
11. **关卡敌人数量**：`敌人数量`、各敌人 `count`/`min_count` 为 PRTS 敌方情报标注值；部分关卡受随机刷新影响（尤其鸭爵/高普尼克/流泪小子/圆仔等），实际游戏存在随机波动，另见 `水月与深蓝之树/关卡敌人数量速查`（已归档 raw，未单独结构化）。
12. **图片格式**：关卡地图与结局 CG 转为 JPEG（宽上限 1000/900）；如需无损原图请按 `manifest.json` 的 `source_url` 重新下载。图片源站要求浏览器 UA/Referer，下载脚本已带完整请求头。
13. **数据时效**：PRTS 中文维基抓取于 2026-12-25/26；主题已于 2023-06-01 完结，最终内容更新为 2025-02-20 集成回顾（3 难度 + No.262 收藏品 + 进化/组合排异机制），本库已包含该最终状态。
