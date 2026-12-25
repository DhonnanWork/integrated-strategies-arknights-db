# IS4 Mechanics / 机制详解

Compiled from `探索者的银凇止境` (main page), `探索者的银凇止境/深入调查`, `探索者的银凇止境/探索者档案` and region tables. See `data/json/` for machine-readable forms.

## 1. Difficulty / 挑战自然

- Integrated Strategies difficulty levels **挑战自然·0 to ·15** stack modifiers and increase score multiplier.
- IS4 removed 简单难度 (easy mode): baseline level 0 already gives **-40% score**, and there are no helper-buff collectibles.
- Added **探索者增益 (Explorer buffs)** tied to challenge difficulty: strengthened collectibles and additional 文化比较 node bonuses.
- At <挑战自然·3+> foldartal may receive 修辞 modifiers; at 3+ certain 文化比较 nodes auto-activate.
- <挑战自然·12+> adds "different 险路恶敌 boss variant may appear" condition (5th floor onwards 35% chance for boss stage variants).

## 2. 抗干扰指数 (Anti-interference Index) & node scouting

Initial value is normally **3** (some squads/profiles/investigations alter it). It controls how many upcoming nodes are scouted:

| Index | Device state | Scouting effect |
|---|---|---|
| 0 (MIN) | 设备失效 | Current next step and all later nodes show only 模糊的预感 (vague: only combat vs non-combat distinguishable). |
| 1–2 | 设备破损 | Only next node is standard-scouted; later nodes are vague. |
| 3 | 正常运作 | Next node + 1 further node standard-scouted. |
| 4–5 | 运行良好 | Next node + 2 further nodes standard-scouted. |
| 6 (MAX) | 专业改装 | All nodes in current region standard-scouted; next node can be 全面勘察 (full scan showing details, e.g. foldartal rewards, enemy type, events). |

- Vague combat nodes may be 紧急作战; a warning popup appears when battle starts.
- Spend **1 index** to move to a side path, or to enter the hidden region via 【树篱之途】.
- Many event options require an index threshold (e.g. >2, >3, >5).

## 3. 坍缩值 / 坍缩等级 / 坍缩范式 (Collapse)

- Initial collapse value: **0**.
- Gains: certain events; losing life in battle (**+1 per battle**, modified by effects); entering a new floor from floor 2 onward (**+3 per floor**, excluding 深埋迷境; modified by effects).
- Reaching thresholds increases **collapse level** and triggers a new collapse paradigm or upgrades an existing one.
- At most **4 paradigms active** at once (level 8 = four upgraded paradigms). Reducing collapse value and dropping levels weakens/removes a random paradigm.
- All seen paradigms are recorded in 冬夜展览馆 → 坍缩范式辑录.

### Collapse level thresholds

| Level | 挑战自然·0 cumulative (+needed) | 挑战自然·1+ cumulative (+needed) |
|---|---|---|
| 0 | 0 (+4) | 0 (+4) |
| 1 | 4 (+4) | 4 (+4) |
| 2 | 8 (+4) | 8 (+4) |
| 3 | 12 (+4) | 12 (+3) |
| 4 | 16 (+4) | 15 (+3) |
| 5 | 20 (+4) | 18 (+3) |
| 6 | 24 (+4) | 21 (+2) |
| 7 | 28 (+4) | 23 (+2) |
| 8 | 32+ | 25+ |

Full paradigm list and effects: `07_foldartal_collapse.md` and `collapse_paradigms.json`.

## 4. 密文板 (Foldartal)

- Two main classes: **布局 / 艾塔布局** (selects target nodes) and **本因 / 法玛谋篇** (applies special effects). Colors: 族群 (RED), 自然 (GREEN), 灵魂 (BLUE); special 视相 (ALL) and 世相 (NONE) entries exist.
- A single board does nothing. Declare a **布局 + 本因** pair at the node map:
  - Layout changes designated nodes, or grants extra buffs when entering/passing them. Nodes that require manual selection must have at least one reachable node of the required kind remaining on the floor.
  - Buffs stack without a per-node cap; same-name "spawn favourable unit" effects apply at most once; buffs stick to the node position.
  - Non-combat resource buffs are granted on entry; combat resource buffs are delivered after victory as "密文遗赠" (can decline).
  - Changed nodes become standard-scouted. Cannot change 命运所指, 险路恶敌 or final battle nodes.
  - Declaring **reduces collapse value by 1** and **consumes both boards**.
- **柯瓦狄协语 (Concord)**: when both boards share the same colour/category, the 本因 board's additional 协语 effect triggers.
- **凯宁嘉修辞 (Rhetoric)**: at challenge difficulty 3+, a rhetoric modifier (延续 / 自足 / 循环 / 广阔) may be attached to a board.
- All obtained foldartal are recorded in 冬夜展览馆 → 密文板研究.

## 5. 远见 (Foresight)

- Triggered on entering a new floor:
  - Collapse level < 3: obtain one foldartal (usable only after reaching the next floor; not counted as owned before then).
  - Collapse level ≥ 3: foresee the next collapse paradigm to be triggered/upgraded. If it shows an advanced paradigm and the base one is later removed, foresight updates to the base one.
- No foresight check at collapse level 8.

## 6. 宝箱 (Chests)

- **宝箱**: +2 源石锭 on breaking.
- **尖刺宝箱**: reflects some damage; +4 源石锭.
- **巨壳藤蔓**: mimics a chest, moves when attacked; +10 源石锭.
- Bonus Originium Ingots settle separately as "无主的财富".

## 7. Other changes and systems

- Map structure changed: more vertical paths; first node of floor 1 always offers 2 different battles.
- New squads/adjusted squads; new node types (see events).
- 前瞻性投资 system: balances are per-theme; reward track includes withdrawal unlock (25), extra shop slot (200/500), 坎诺特印记 collectible (325), container refresh unlocked via 文化比较.
- Target Life still has a cap; **护盾值 (Shield)** absorbs life loss. Command level increases also raise life cap; changing life cap grants/removes equal life (minimum 1).
- 科考记录 (Research Record) levels grant rewards using 生态标本; 文化比较 uses 理性视阈 (1 per 200 score in regular mode, even after max research level).
- 探索者档案: 8 monthly special squads with fixed operator, initial stats/collectibles, squad pool, exclusive 命运所指 event and reward task.
- 深入调查: separate mode with 调查等级/熟练度 instead of command level, 调查装备, retreat instead of failure in non-boss battles (-2 life cap), 7 shop slots, fixed final boss at floor 5 end, ending 短暂光芒.

## 8. Regions / 区域

| # | Region | Node length | Max branches | Layout |
|---|---|---:|---:|---|
| 1 | 初霜湖泽 | 4 | 3 | 【2个战斗节点】→【？个？？？？】→【？个？？？？】→【2个诡意行商】 |
| 2 | 密静林地 | 4 | 3 | 【2个战斗节点/不期而遇】→【？个？？？？】→【？个？？？？】→【2个得偿所愿】 |
| 3 | 昧明冻土 | 5 | 4 | 【3个战斗节点/不期而遇】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【险路恶敌】 |
| 4 | 积冰岩骸 | 5 | 4 | 【3个战斗节点/不期而遇】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【3个得偿所愿】 |
| 5 | 无瑕花园 | 6 | 4 | 【3个战斗节点/不期而遇】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个命运所指】→【险路恶敌】 |
| 6 | 远见之构 | 4 | 2 | 【诡意行商】→【2个非战斗节点】→【2个战斗节点】→【险路恶敌】 |
| 7 | 永恒之尘 | 5 | 1 | 【诡意行商】→【命运所指（重构）】→【战斗节点（第6层）】→【命运所指（探索者的一小步）】→【险路恶敌】 |
| hidden | 深埋迷境 | ？ |  | ①【3个诡意行商】→【3个诡意行商】<br>②【2个不期而遇/失与得】→【2个不期而遇/失与得】<br>③【2个非战斗节点】→【2个非战斗节点】→【2个非战斗节点】<br>④【2个战斗节点】→【3个非战斗节点】→【不期而遇/兴致盎然】<br>⑤【2个战斗节点】→【2个非战斗节点】→【不期而遇/兴致盎然】<br>⑥【2个战斗节点】→【2~3个战斗节点】→【2个不期而遇】<br>⑦【3个战斗节点】→【1个得偿所愿】<br>⑧【3个战斗节点】→【2个战斗节点】<br>⑨【2个战斗节点】→【3个战斗节点】 |

Descriptions and lose texts are in `regions.json`; ending routes are in `03_endings.md`.

## 9. Squads (分队)

| ID | Squad | Effect | Unlock |
|---|---|---|---|
| 14 | 永恒狩猎分队 | 目标生命上限+2，非完美作战使坍缩值额外+1，完美作战后坍缩值-2 | 文化比较中解锁【阈限认知】 |
| 15 | 生活至上分队 | 初始携带3个随机密文板，远见预知时总会预知密文板 | 文化比较中解锁【交往范式】 |
| 16 | 科学主义分队 | 进入第一层【初霜湖泽】时抗干扰指数重设为0，每进入新的一层抗干扰指数+2 | 文化比较中解锁【工具理性】 |
| 17 | 特训分队 | 初始护盾值+3，进阶干员不消耗希望 | 在多局游戏中累计获得1000指挥经验 |
| 1 | 指挥分队 | 目标生命上限+2，每次战斗结束后额外回复1目标生命 | 初始解锁 |
| 2 | 集群分队 | 可携带干员+2，可同时部署人数+2 | 通过第三层【昧明冻土】 |
| 3 | 后勤分队 | 初始源石锭+20，初始希望+2 | 在多局游戏中累计获得200源石锭 |
| 4 | 矛头分队 | 初始目标生命值变为1，所有干员的攻击力+15%，生命值+15% | 剩余10点以上目标生命时完成游戏结局 |
| 5 | 突击战术分队 | 招募和进阶4星以上的【近卫】【先锋】干员时希望降低2点和1点，随机直升概率大幅提升分队直升效果与其他随机直升判定相互独立，具体效果如下：<br>对分队对应的各单个职业中非临时/助战招募的干员进行如下三次独立判定：<br>①选择所有持有且满足条件的4星干员共2名，每名干员各有80%的概率直升<br>②选择所有持有且满足条件的5星干员共3名，每名干员各有80%的概率直升<br>③选择所有持有且满足条件的6星干员共6名，有35%的概率令这6名干员同时直升 | 拥有合计至少5名先锋或近卫干员完成游戏结局 |
| 6 | 堡垒战术分队 | 招募和进阶4星以上的【重装】【辅助】干员时希望降低2点和1点，随机直升概率大幅提升 | 拥有合计至少5名重装或辅助干员完成游戏结局 |
| 7 | 远程战术分队 | 招募和进阶4星以上的【医疗】【狙击】干员时希望降低2点和1点，随机直升概率大幅提升 | 拥有合计至少5名医疗或狙击干员完成游戏结局 |
| 8 | 破坏战术分队 | 招募和进阶4星以上的【术师】【特种】干员时希望降低2点和1点，随机直升概率大幅提升 | 拥有合计至少5名术师或特种干员完成游戏结局 |
| 10 | 高规格分队 | 初始招募时额外获得1张随机精锐招募券，5星干员随机直升概率大幅提升每次招募时有80%的概率出现1名5星干员的直升 | 拥有不小于15名干员时完成游戏结局 |

## 10. Expeditioner profiles (探索者档案)

| Month | Title | Operator | Initial stats (life/hope/gold/squad/interference) | Initial collectible | Task |
|---|---|---|---|---|---|
| 2023年7月 | 探足 | 麦哲伦 | 4/6/6/6/3 | 166 支柱-勤奋 | 累计使用25个麦哲伦的召唤物 |
| 2023年8月 | 直视 | 提丰 | 4/6/6/6/3 | 185 溃决之手 | 累计部署10次提丰 |
| 2023年9月 | 告别 | 寒檀 | 4/6/6/6/3 | 103 迷梦香精 | 累计开启10次寒檀的“女巫之泪” |
| 2023年10月 | 未见终局 | 凛视 | 4/6/6/6/3 | 211 指路藤偶 | 累计开启10次凛视的“我见枯朽之后” |
| 2023年11月 | 没有终点的小径 | 史尔特尔 | 4/6/6/6/3 | 229 “岁怒” | 累计部署10次史尔特尔 |
| 2023年12月 | 血脉 | 缪尔赛思 | 4/6/6/6/3 | 138 空羽兽 | 累计部署10次缪尔赛思的战术点 |
| 2024年1月 | 使命 | 凯尔希 | 4/6/6/6/3 | 230 “文明的存续” | 累计部署20次Mon3tr |
| 2024年2月 | 恒在 | 安洁莉娜 | 4/6/6/6/3 | 144 移云者图腾 | 累计部署10次安洁莉娜 |

## 11. Deep investigation entries (深入调查)

| Code | Category | Title | Target | Initial collectibles |
|---|---|---|---|---|
| 0-0 | Kynning 歧途之始 | 观察者的视野 | 到达第三层【昧明冻土】<br>且 调查等级达到8级 | 033 |
| 1-1 | Sjón 1 追逐命运 | 吹号者的视野 | 招募4名4星及以上干员<br>且 调查等级达到8级 | 139, 140 |
| 1-2 | Sjón 1 追逐命运 | 营商者的视野 | 获得100源石锭（不计初始）<br>且 调查等级达到8级 | 194, 196 |
| 1-3 | Sjón 1 追逐命运 | 勘察者的视野 | 抗干扰指数达到7点<br>且 调查等级达到8级 | 202, 235 |
| 1-4 | Sjón 1 追逐命运 | 天真者的视野 | 进入3次失与得<br>且 调查等级达到8级 | 236, 201 |
| 1-5 | Sjón 1 追逐命运 | 护卫者的视野 | 遭遇险路恶敌1次 特指进入了类型为“险路恶敌”作战的节点，参考后述特殊环境的记录<br>且 调查等级达到8级 |  |
| 1-6 | Sjón 1 追逐命运 | 环游者的视野 | 遭遇战斗节点6次<br>且 调查等级达到8级 | 071, 074, 077 |
| 2-1 | Sjón 2 异常因果 | 受困者的视野 | 到达第4层【积冰岩骸】<br>且 调查等级达到8级 | 208, 232, 233 |
| 2-2 | Sjón 2 异常因果 | 观光者的视野 | 遭遇紧急作战4次<br>且 调查等级达到8级 | 106, 204 |
| 2-3 | Sjón 2 异常因果 | 复仇者的视野 | 击杀200个敌人<br>且 调查等级达到8级 | 093, 095 |
| 3-1 | Sjón 3 昏黑远见 | 愚痴者的视野 | 获得12个收藏品（不计初始）<br>且 调查等级达到8级 | 209, 210, 234 |
| 3-2 | Sjón 3 昏黑远见 | 异化者的视野 | 宣告4次密文板<br>且 调查等级达到8级 |  |
| 3-3 | Sjón 3 昏黑远见 | 先知者的视野 | 进行2次完美作战<br>且 调查等级达到8级 | 192, 207, 213 |

Category unlock rules: 初始解锁。; 完成 歧途之始 - 观察者的视野 的调查条目以解锁此分类。; 完成【异常因果】分类条目中任意一个调查条目的调查目标以解锁此分类。; 完成【追逐命运】分类条目中任意三个调查条目的调查目标以解锁此分类。.
