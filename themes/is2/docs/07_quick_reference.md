# Quick Reference — IS2 傀影与猩红孤钻

## Counts

| Thing | Count | Where |
|---|---|---|
| Collectibles | 245 (238 numbered + 7 PCS) | data/json/collectibles.json · docs/04_collectibles.md |
| Events | 45 | data/json/events.json · docs/03_events.md |
| Event options (initial) | 100 | data/csv/event_options.csv |
| Event outcome scenes | 122 | data/csv/event_outcomes.csv |
| Stages | 54 (36 NO / 9 DF / 4 DU / 5 SP) | data/json/stages.json · docs/05_stages.md |
| Emergency variants | 36 (all ISW-NO) | data/csv/stage_emergency.csv |
| Endings | 4 | data/json/endings.json · docs/02_endings.md |
| Squads | 10 | data/json/squads.json |
| Plays | 26 (13 normal + 13 crimson) | data/json/plays.json |
| Tactical items | 6 | data/json/tactical_items.json |
| Hallucinations | 13 base + 7 fusion | data/json/hallucinations.json |
| Deep Investigation | 12 | data/json/deep_investigation.json |
| Monthly squads | 8 | data/json/monthly_squads.json |
| Castle Notes levels | 155 | data/json/castle_notes.json |
| Backstage nodes | 45 | data/json/backstage.json |
| Illustrations | 41 | data/json/illustrations.json |

## Ending quick lookup

| Ending | Boss | Stage | Key pickup / trigger |
|---|---|---|---|
| 1 舞会终场 | 卢西恩，“猩红血钻” | ISW-DF 覆水难收 | No 恍悟/初幕; clear Ⅴ layer |
| 2 滑稽喜剧 | 伤心的大锁 | ISW-DF 别无所求 | Clear Ending 1 (正式调查+); 解脱？ → 残破的玩偶; optional 疯狂玩偶 → 无用的剪刀, 解脱 → 空白遗书 |
| 3 盛大揭幕 | “剧团喉舌” | ISW-DF 诸事不顺 | Clear Ending 2; 赴宴 → 替罪领巾; Ⅲ层险路恶敌 → 替补演员; 追随者集会 → 恍悟; pass Ⅴ with 恍悟 |
| 4 沉默之章 | “剧作家” | ISW-DF 再启新篇 | Expansion II; any ending on 正式调查+; 别打扰他们 → ISW-SP 自缚 → 死囚之舞; 复仇剧 → ISW-SP 观察 → 初幕; pass Ⅴ with 初幕 |

## Key collectibles

| ID | Name | Condition / acquisition | Effect |
|---|---|---|---|
| 198 | 眼熟的雕像 | 在被困的人事件中选择消耗所有源石锭的“交换必须公正平等”选项 | 所有敌方单位的攻击速度-15 |
| 207 | 《世间的美与丑》 | 在一次战斗中累计失去20目标生命（包含战斗失败） / 在“鉴赏家”事件中选择“两件都给她看看”选项 | 仅一次，在非区域最终战斗中失败时不结束探索，目标生命+10并继续下一步行动 |
| 208 | 残破的玩偶 | 完成游戏结局 / 在解脱？事件中选择消耗1希望的“太可怜了，仔细观赏”选项 | 让探索走向不同的结局 |
| 209 | 无用的剪刀 | 完成游戏结局 / 在疯狂玩偶事件中连续3次选择消耗1目标生命的“护住玩偶”选项 | 立即获得源石锭+11，希望+3 |
| 210 | 空白遗书 | 完成游戏结局 / 在解脱事件中选择“询问对方姓名”选项 | 使【伤心的大锁】自愈能力失效 |
| 211 | 替罪领巾 | 达成"滑稽喜剧"结局 / 在赴宴事件中选择“白得一套衣服”选项 | 所有我方单位的部署费用+2 |
| 212 | 替补演员 | 达成"滑稽喜剧"结局 / 通过【第Ⅲ层 故土残躯】后选择该收藏品作为奖励 | 所有我方单位的攻击力、防御力、生命+3% |
| 213 | 恍悟 | 达成"滑稽喜剧"结局 / 在追随者集会事件中选择“推门而入”选项 | 所有我方单位的部署费用-3，攻击力、防御力、生命+5%，让探索走向不同的结局 |
| 214 | 死囚之舞 | 【内容拓展 · 二】后，完成一次游戏结局 / 通过关卡ISW-SP 自缚 | 所有干员的再部署时间-10% |
| 215 | 初幕 | 【内容拓展 · 二】后，完成一次游戏结局 / 通过关卡ISW-SP 观察 | 希望+3，让探索走向不同的结局 |
| 216 | 今日菜谱 | 在不损失目标生命的情况下胜利紧急作战【先来后到】 | 所有我方单位受到的治疗和生命回复效果+40% |
| 217 | “迷醉荷谟伊” |  | 所有我方单位每秒回复2%的最大生命值 |
| 218 | 女皇之愿 |  | 所有我方单位获得15%物理与法术闪避 |
| 219 | 凯旋号角 |  | 敌人受到的一次性晕眩、寒冷、冰冻等异常效果影响时间提高100% |
| 220 | 高闪相机 | 在不损失目标生命的情况下胜利紧急作战【雪山上的来客】 | 敌人受到的一次性晕眩、寒冷、冰冻等异常效果影响时间提高110% |

## Enemy-count quick sheet (关卡敌人数量速查)

Base enemy count without 鸭爵 / 高普尼克 / 流泪小子 / 圆仔. In 险路恶敌, 鸭爵与雇员 and 特殊挑战 stages these do not randomly spawn.

| Code | Stage | Floor | Base count |
|---|---|---|---|
| ISW-NO | 与虫为伴 | Ⅰ | 33-34 |
| ISW-NO | 驯兽小屋 | Ⅰ | 31 |
| ISW-NO | 礼炮小队 | Ⅰ | 32-34 |
| ISW-NO | 意外 | Ⅰ | 44 |
| ISW-NO | 死斗 | Ⅰ | 22 |
| ISW-NO | 压轴登场 | Ⅱ | 45 |
| ISW-NO | 巡逻队 | Ⅱ | 33-34 |
| ISW-NO | 落魄骑士 | Ⅱ | 19或21 |
| ISW-NO | 分赃不均 | Ⅱ | 26 |
| ISW-NO | 先来后到 | Ⅱ | 39/40 |
| ISW-NO | 正义 | Ⅲ | 64-66 |
| ISW-NO | 似曾相识 | Ⅲ | 26-27 |
| ISW-NO | 酒商运输队 | Ⅲ | 77 |
| ISW-NO | 从众效应 | Ⅲ | 159-162 |
| ISW-NO | 斗兽笼 | Ⅲ | 55 |
| ISW-NO | 首演 | Ⅲ | 31 |
| ISW-NO | 感化 | Ⅲ | 31 |
| ISW-NO | 雕匠与石像 | Ⅲ | 34/39 |
| ISW-NO | 步步紧逼 | Ⅳ | 36 |
| ISW-NO | 阴云笼罩 | Ⅳ | 51 |
| ISW-NO | 烟花秀 | Ⅳ | 27或29 |
| ISW-NO | 永无尽头 | Ⅳ | 31 |
| ISW-NO | 远方来客 | Ⅳ | 47-49 |
| ISW-NO | 共舞 | Ⅳ | 19-23 |
| ISW-NO | 鲍勃酒品 | Ⅳ | 50/54 |
| ISW-NO | 雪山上的来客 | Ⅳ | 58 |
| ISW-NO | 无人机起降库 | Ⅴ | 64-65 |
| ISW-NO | 红雾弥漫 | Ⅴ | 59 |
| ISW-NO | 仪式之夜 | Ⅴ | 46 |
| ISW-NO | 彻骨冰寒 | Ⅴ | 61或63或65 |
| ISW-NO | 危机四伏 | Ⅴ | 40 |
| ISW-NO | 惊喜工厂 | Ⅴ | 47 |
| ISW-NO | 荒唐把戏 | Ⅴ | 48 |
| ISW-NO | 隔岸观火 | Ⅴ | 26 |
| ISW-NO | 萨卡兹的渴求 | Ⅵ | 55 |
| ISW-NO | 乌萨斯的渴求 | Ⅵ | 40/42 |

## Stage index by floor

- **Floor Ⅰ:** ISW-NO 与虫为伴 (`ro1_n_1_1`, 一般作战 / 紧急作战); ISW-NO 驯兽小屋 (`ro1_n_1_2`, 一般作战 / 紧急作战); ISW-NO 礼炮小队 (`ro1_n_1_3`, 一般作战 / 紧急作战); ISW-NO 意外 (`ro1_n_1_4`, 一般作战 / 紧急作战); ISW-NO 死斗 (`ro1_n_1_5`, 一般作战 / 紧急作战)
- **Floor Ⅱ:** ISW-NO 压轴登场 (`ro1_n_2_1`, 一般作战 / 紧急作战); ISW-NO 巡逻队 (`ro1_n_2_2`, 一般作战 / 紧急作战); ISW-NO 落魄骑士 (`ro1_n_2_3`, 一般作战 / 紧急作战); ISW-NO 分赃不均 (`ro1_n_2_4`, 一般作战 / 紧急作战); ISW-NO 先来后到 (`ro1_n_2_5`, 一般作战 / 紧急作战)
- **Floor Ⅲ:** ISW-NO 正义 (`ro1_n_3_1`, 一般作战 / 紧急作战); ISW-NO 似曾相识 (`ro1_n_3_2`, 一般作战 / 紧急作战); ISW-NO 酒商运输队 (`ro1_n_3_3`, 一般作战 / 紧急作战); ISW-NO 从众效应 (`ro1_n_3_4`, 一般作战 / 紧急作战); ISW-NO 斗兽笼 (`ro1_n_3_5`, 一般作战 / 紧急作战); ISW-NO 首演 (`ro1_n_3_6`, 一般作战 / 紧急作战); ISW-NO 感化 (`ro1_n_3_7`, 一般作战 / 紧急作战); ISW-NO 雕匠与石像 (`ro1_n_3_8`, 一般作战 / 紧急作战); ISW-DF 开门请当心 (`ro1_b_1`, 险路恶敌); ISW-DF 大盗当头 (`ro1_b_2`, 险路恶敌); ISW-DF 恐怖传说 (`ro1_b_3`, 险路恶敌); ISW-DF 悦耳杀机 (`ro1_b_4`, 险路恶敌); ISW-DF 寒渊惜别 (`ro1_b_5`, 险路恶敌)
- **Floor Ⅳ:** ISW-NO 步步紧逼 (`ro1_n_4_1`, 一般作战 / 紧急作战); ISW-NO 阴云笼罩 (`ro1_n_4_2`, 一般作战 / 紧急作战); ISW-NO 烟花秀 (`ro1_n_4_3`, 一般作战 / 紧急作战); ISW-NO 永无尽头 (`ro1_n_4_4`, 一般作战 / 紧急作战); ISW-NO 远方来客 (`ro1_n_4_5`, 一般作战 / 紧急作战); ISW-NO 共舞 (`ro1_n_4_6`, 一般作战 / 紧急作战); ISW-NO 鲍勃酒品 (`ro1_n_4_7`, 一般作战 / 紧急作战); ISW-NO 雪山上的来客 (`ro1_n_4_8`, 一般作战 / 紧急作战)
- **Floor Ⅴ:** ISW-NO 无人机起降库 (`ro1_n_5_1`, 一般作战 / 紧急作战); ISW-NO 红雾弥漫 (`ro1_n_5_2`, 一般作战 / 紧急作战); ISW-NO 仪式之夜 (`ro1_n_5_3`, 一般作战 / 紧急作战); ISW-NO 彻骨冰寒 (`ro1_n_5_4`, 一般作战 / 紧急作战); ISW-NO 危机四伏 (`ro1_n_5_5`, 一般作战 / 紧急作战); ISW-NO 惊喜工厂 (`ro1_n_5_6`, 一般作战 / 紧急作战); ISW-NO 荒唐把戏 (`ro1_n_5_7`, 一般作战 / 紧急作战); ISW-NO 隔岸观火 (`ro1_n_5_8`, 一般作战 / 紧急作战); ISW-DF 覆水难收 (`ro1_b_6`, 险路恶敌); ISW-DF 别无所求 (`ro1_b_7`, 险路恶敌)
- **Floor Ⅵ:** ISW-NO 萨卡兹的渴求 (`ro1_n_6_1`, 一般作战 / 紧急作战); ISW-NO 乌萨斯的渴求 (`ro1_n_6_2`, 一般作战 / 紧急作战); ISW-DF 诸事不顺 (`ro1_b_8`, 险路恶敌); ISW-DF 再启新篇 (`ro1_b_9`, 险路恶敌)

## Special event → battle mapping

| Battle stage | Stage id | Trigger event | Event floors | Category |
|---|---|---|---|---|
| ISW-DU 鸭爵的戏剧 | ro1_t_1 | 鸭爵主演？ | I,II | 鸭爵表演 |
| ISW-DU 鸭爵的宴会 | ro1_t_2 | 鸭爵的宴会 | III | 鸭爵表演 |
| ISW-DU 高普尼克之拳 | ro1_t_3 | 即兴鸭子演出 | IV | 鸭爵表演 |
| ISW-DU 这位乌萨斯人 | ro1_t_4 | 有关那位乌萨斯人 | V | 鸭爵表演 |
| ISW-SP “骑士对决” | ro1_ev_1 | 幽影狂言 | IV | 特殊挑战 |
| ISW-SP 邪异囚笼 | ro1_ev_2 | 受缚之血 | III,IV | 特殊挑战 |
| ISW-SP 无序盛宴 | ro1_ev_3 | 艺术与疯狂 | IV,V | 特殊挑战 |
| ISW-SP 自缚 | ro1_ev_4 | 别打扰他们 | II,III | 特殊挑战 |
| ISW-SP 观察 | ro1_ev_5 | 复仇剧 | IV,V | 特殊挑战 |

## Regions quick table

| Floor | Region | Base length | Max branches | Layout | Endings |
|---|---|---|---|---|---|
| Ⅰ | 迷雾歧途 | 4 | 3 | 【1个战斗节点】→【2~3个不期而遇/幕间余兴】→【？个？？？？】→【诡意行商】 | — |
| Ⅱ | 落阳庭院 | 4 | 3 | 【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个古堡馈赠】 | — |
| Ⅲ | 故土残躯 | 6 | 3 | 【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【险路恶敌】 | — |
| Ⅳ | 噩梦之始 | 6 | 3 | 【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个古堡馈赠】 | — |
| Ⅴ | 血月长廊 | 7 | 3 | 【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【险路恶敌】 | 舞会终场 / 滑稽喜剧 |
| Ⅵ | 渴欲大厅 | 4 | 1 | 【诡意行商】→【安全的角落】→【1个战斗节点】→【险路恶敌】 | 盛大揭幕 / 沉默之章 |

## Investment thresholds

| Deposit | Reward |
|---|---|
| 25 | 诡意行商中会额外出售一个商品 |
| 100 | 解锁收藏品【无瑕宝玉】(ID 013) |
| 200 | “前瞻性投资系统”中开放“余额提取”功能 |
| 325 | 解锁收藏品【金酒之杯】(ID 167) |
| 500 | 诡意行商中会额外出售一个商品 |

## File map

- `data/json/` — structured data (meta, events, collectibles, stages, endings, squads, plays, tactical_items, hallucinations, deep_investigation, monthly_squads, castle_notes, backstage, illustrations, difficulties, regions, node_types, investment)
- `data/csv/` — matching CSVs
- `raw/` — archived PRTS wikitext + rendered HTML + meta JSON for every fetched page
- `assets/images/` — collectible icons, stage maps, ending CGs, play/tactical/squad icons, illustrations + `manifest.json`
- `docs/` — this set of docs
