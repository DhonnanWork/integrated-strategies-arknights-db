#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
from pathlib import Path
from collections import Counter, OrderedDict
ROOT = Path('/tmp/opencode/is5-scrape')
J = ROOT/'data/json'; D = ROOT/'docs'; D.mkdir(parents=True, exist_ok=True)

def rj(n): return json.loads((J/n).read_text(encoding='utf-8'))
def mdc(s):
    if s is None: return ''
    s = str(s).strip()
    s = s.replace('|', '\\|').replace('\n', '<br>')
    return s
def plain(s):
    return (s or '').replace('\n', ' / ')

def main():
    meta = rj('meta.json'); events = rj('events.json'); cols = rj('collectibles.json')
    th = rj('thoughts.json'); stages = rj('stages.json'); endings = rj('endings.json')
    squads = rj('squads.json'); diffs = rj('difficulties.json'); regs = rj('regions.json')
    narrs = rj('narrators.json'); deep = rj('deep_exploration.json'); eras = rj('eras.json')
    imp = rj('impression.json'); craft = rj('crafting.json'); nodes = rj('nodes.json')
    systems = rj('systems.json'); updates = rj('updates.json'); init = rj('initial_state.json')
    quick = rj('quickcheck.json')

    # ---------------- 01 overview ----------------
    c = meta['counts']; out = []
    out.append(f"# 萨卡兹的无终奇语 / Sarkaz's Furnaceside Fables — 集成战略 #5 (IS5)\n")
    out.append(f"> 死魂灵的声音将你引离现实。  \n> 一场仪式，一场沟通。  \n> 超脱大地的畅想即将开始。\n")
    out.append("## 基本信息\n")
    out.append("| 项目 | 内容 |\n|---|---|\n")
    out.append(f"| 中文名 | {meta['full_name_cn']} |\n")
    out.append(f"| 英文名 | {meta['name_en']} ({meta['subtitle_en']}) |\n")
    out.append(f"| 主题编号 | IS5（内部代号 `{meta['internal_code']}`） |\n")
    out.append(f"| CN 上线 | {meta['release_cn']} |\n")
    out.append(f"| 最终更新 | {meta['final_update_cn']}（内容拓展Ⅲ：深入探索） |\n")
    out.append(f"| 当前状态 | {meta['status']} |\n")
    out.append(f"| 解锁条件 | {meta['unlock_condition']} |\n")
    out.append(f"| 官网 | {meta['official_url']} |\n")
    out.append(f"| PRTS 主页 | {meta['prts_url']} |\n")
    out.append(f"| 数据快照 | {meta['snapshot_date']} |\n\n")
    out.append(f"![主题图](../{meta.get('theme_image_path','')})\n\n")
    out.append("## 数据规模\n")
    out.append("| 数据 | 数量 | 明细 |\n|---|---|---|\n")
    out.append(f"| 事件条目 | {c['events']} | {', '.join(f'{k} {v}' for k,v in c['event_types'].items())} |\n")
    out.append(f"| 事件选项 | {c['event_options']} | 分布于 {c['event_scenes']} 个场景/分支段落 |\n")
    out.append(f"| 收藏品 | {c['collectibles']} | " + ', '.join(f'{k} {v}' for k,v in c['collectibles_by_category'].items()) + " |\n")
    out.append(f"| 思绪 | {c['thoughts']} | " + ', '.join(f'{k} {v}' for k,v in c['thoughts_by_category'].items()) + " |\n")
    out.append(f"| 关卡 | {c['stages']} | " + ', '.join(f'{k} {v}' for k,v in c['stages_by_category'].items()) + f"；其中 {c['stages_missing_source']} 个 PRTS 无页面（隐藏关卡占位） |\n")
    out.append(f"| 结局 | {c['endings']} + {c['extra_endings']} | 5 个编号结局 + 1 个隐藏失败/死亡分支「无迹可寻」 |\n")
    out.append(f"| 分队 | {c['squads']} | 含内容拓展Ⅰ/Ⅱ新增分队 |\n")
    out.append(f"| 难度等级 | {c['difficulties']} | 直面魂灵 0 ~ 18 |\n")
    out.append(f"| 区域 | {c['regions']} 个常规/隐藏层 + 1 个诡谲断章 | 5 个常规层（I~V）+ 隐藏层 VI / 6b / VII + 特殊层「诡谲断章」 |\n")
    out.append(f"| 年代 | {c['eras']} | 天灾/魔王/苦难/金融/奇观/拥挤/哲学/繁荣/悖论 |\n")
    out.append(f"| 事件节点类型 | {c['nodes']} | 含刷新/解读/印象重建等特殊节点 |\n")
    out.append(f"| 固定解读配方 | {c['crafting_recipes']} | 含结局相关配方 3 条 |\n")
    out.append(f"| 讲述者（月度） | {c['narrators']} | 2024-07 ~ 2025-02 共 8 期 |\n")
    out.append(f"| 深入探索条目 | {c['deep_exploration_entries']} | 4 章共 12 个调查条目 |\n\n")
    out.append("## 主题更新记录\n")
    out.append("| 日期 | 更新 | 内容 |\n|---|---|---|\n")
    for u in updates:
        out.append(f"| {u['date']} | {mdc(u['major'])} | {mdc(u['details'])} |\n")
    out.append("\n## 目录与文件说明\n")
    out.append("| 路径 | 内容 |\n|---|---|\n")
    out.append("| `raw/templates/` | PRTS 页面 wikitext 原始存档（14 个页面） |\n")
    out.append("| `raw/html/` | PRTS 页面渲染 HTML 原始存档（14 个页面） |\n")
    out.append("| `raw/raw_stages/` | 77 个关卡页 wikitext 存档（第 78 个隐藏关卡在 PRTS 无页面） |\n")
    out.append("| `raw/stage_titles.json` | 关卡一览中 IS5 全部 78 个关卡链接顺序 |\n")
    out.append("| `data/json/` | 结构化数据（events/collectibles/thoughts/stages/endings/eras/systems 等 19 个 JSON） |\n")
    out.append("| `data/csv/` | 与 JSON 对应的 CSV 表格（17 个） |\n")
    out.append("| `assets/images/` | 收藏品图标 296、思绪图标 54、关卡地图 77、结局 CG 5、年代图标 9、主题图 1；`manifest.json` 记录映射 |\n")
    out.append("| `docs/` | 本目录：可读 Markdown 文档 |\n")
    out.append("| `scripts/` | 抓取、解析、构建文档与图片的脚本，可复现 |\n")
    out.append("| `REPORT.md` | 抓取报告、来源、校验与已知缺口 |\n\n")
    out.append("## 数据约定与角标\n")
    out.append("- 收藏品稀有度：`0` / `1` / `2`（游戏内普通 / 稀有 / 贵重三档；PRTS 模板值即 0/1/2）。\n")
    out.append("- 收藏品 `badges` 角标含义（源自 PRTS 想象实体图鉴页首说明）：\n")
    out.append("  - `notrade`：不可在【失与得】节点交换。\n")
    out.append("  - `stack`：计数/叠加机制收藏品。\n")
    out.append("  - `oneoff`：一次性收藏品，生效后不可再触发。\n")
    out.append("  - `suit_king`：国王收藏品（可被【诸王的冠冕】识别）。\n")
    out.append("  - `suit_demonking`：魔王收藏品（可被【魔王的祭器】识别）。\n")
    out.append("  - `type_curse`：诡谲断章收藏品（可被【论断】类收藏品识别）。\n")
    out.append("  - `truth_common` / `truth_advanced` / `truth_rare` / `truth_flash`：可在【去伪存真】寻常奖励 / 高级奖励 / 稀有奖励 / 灵光乍现中出现。\n")
    out.append("  - `merchant_refresh`：需印象重建加深“刷新后更容易销售贵重收藏品”后有概率在诡意行商出售。\n")
    out.append("  - `final_chorus_wealth`：可在“终曲合声”进入保护目标点后作为“无主的财富”掉落。\n")
    out.append("  - `noshop`：不在诡意行商中出售。\n")
    out.append("  - `dlc1` / `dlc2`：内容拓展·Ⅰ / 内容拓展·Ⅱ 追加。\n")
    out.append("- 事件 `type` 由 PRTS 模板 `etype` 与键名前缀（res/normal/bat/rec/relic/pick/fin/sala/ent 等）推断；无 `etype` 的 `spring` 归入不期而遇。\n")
    out.append("- 事件 `options[].dest` 保留 PRTS 原始目标场景序号；`scenes[]` 为完整场景/分支序列，`outcomes[]` 为除首场景外的分支摘要。\n")
    out.append("- 关卡 `enemy_groups[]` 保留不同难度/模式分组（简单/普通/困难/其他，普通作战/紧急作战等）；`enemies[]` 为带 `group` 的平铺列表，平铺中同组敌人保留原 `slot`。\n")
    out.append("- 关卡 `floor` 来自关卡一览层级图标：`1`~`7`、`6b`（逍遥兰若）、`未知`（诡谲断章/隐藏层）；鸭爵与雇员、狭路相逢、特殊挑战、坎诺特挑战不标层数。\n")
    out.append("- 关卡 `expansion` 来自关卡一览中 `[Ⅰ]`/`[Ⅱ]` 角标；`challenge` 为挑战性关卡（flag），`rolling_ancestor_variant` 为受【滚动先祖】影响的强化版（bullseye）。\n")
    (D/'01_overview.md').write_text(''.join(out), encoding='utf-8')

    # ---------------- 02 mechanics ----------------
    o = []
    o.append("# 机制与系统\n\n")
    o.append("## 初始状态（无分队/收藏品/历史重构影响）\n")
    o.append("| 项目 | 初始值 |\n|---|---|\n")
    for k, v in init.items(): o.append(f"| {k} | {v} |\n")
    o.append("\n- 开始探索前需选择模式；开始后有一分钟“清理思绪时间”。\n")
    o.append("- 护盾值可抵消目标生命降低；目标生命不超过上限。\n")
    o.append("- 指挥等级提升时：3/6 级各 +1 目标生命上限；2/5/8/10 级各 +2 思维负荷临界点上限。\n\n")
    o.append("## 游戏模式\n")
    o.append("| 模式 | 说明 |\n|---|---|\n")
    for m in systems['modes']: o.append(f"| {m['name']} | {m['description']} |\n")
    o.append("\n## 难度：直面魂灵\n")
    o.append("从「直面魂灵」通关后逐级解锁下一级，最高「直面魂灵·18」。\n\n")
    o.append("| 等级 | 难度名 | 追加条件 | 得分效率 | 敌人难度 | 年代进程 | 思维负担 |\n|---|---|---|---|---|---|---|\n")
    for d in diffs:
        o.append(f"| {d['level']} | {mdc(d['name'])} | {mdc(d['condition'])} | {mdc(d['score_efficiency'])} | {mdc(d['enemy_difficulty'])} | {mdc(d['era_progress'])} | {mdc(d['thought_burden'])} |\n")
    o.append("\n- 难度 3~5 / 6~8 / 9~18：多元奇物收藏品效果依次强化为「巧思的 / 幻想的 / 架空的」。\n- 难度 ≥3/6/9 时，若历史重构已点亮对应节点，「五百翻页的笔记 / 三千往返的构筑 / 一万循环的通视」自动生效。\n- 难度 5 思维负担变为标准；难度 6 年代进入扩张期；难度 18 思维负担变为崩溃。\n\n")
    o.append("## 分队（共 17 个）\n")
    o.append("| ID | 分队 | 效果 | 解锁条件 | 批次 |\n|---|---|---|---|---|\n")
    for s in squads:
        o.append(f"| {s['id']} | {mdc(s['name'])} | {mdc(s['effect'])} | {mdc(s['unlock'])} | {mdc(s['expansion'])} |\n")
    o.append("\n- 「异想天开分队」随机组合 25 种效果（另有“老手”组合表，详见主页面原文/`raw/templates/萨卡兹的无终奇语.wiki`）。\n\n")
    o.append("## 思绪与思维负荷\n")
    o.append("每缕思绪有「稀有度（★1~4）」与「负荷」；探索队伍拥有「思维负荷临界点」。\n\n")
    for k, v in systems['thought_system']['load_rules'].items():
        if k == 'states': continue
        if k == 'operator_load_table':
            o.append("### 干员负荷提供量表（至多选择 3 名干员提升临界点）\n")
            o.append("| 稀有度 | 精英1 | 精英2 |\n|---|---|---|\n")
            for r in v:
                if 'note' in r: o.append(f"| 备注 | {r['note']} | |\n")
                else: o.append(f"| {r['rarity']} | {r['elite1']} | {r['elite2']} |\n")
            o.append("\n")
        else:
            o.append(f"- **{k}**：{v}\n")
    o.append("\n### 思维状态\n")
    o.append("| 状态 | 条件 | 效果 |\n|---|---|---|\n")
    for stt in systems['thought_system']['load_rules']['states']:
        o.append(f"| {stt['state']} | {mdc(stt['condition'])} | {mdc(stt['effect'])} |\n")
    o.append("\n### 思绪用途\n")
    for u in systems['thought_system']['other_uses']: o.append(f"- {u}\n")
    o.append("\n## 年代（共 9 种）\n")
    o.append("年代持续若干步（离开节点时 -1），同时只存在一种；没有年代时每离开一个节点有概率进入年代；离开年代后下1步内不会进入新年代。\n\n")
    o.append("| # | 年代 | 描述 | 持续 | 成型期 | 扩张期 | 鼎盛期 |\n|---|---|---|---|---|---|---|\n")
    for e in eras:
        o.append(f"| {e['num']} | {e['name']} | {mdc(e['quote'])} | {mdc(e['duration'])} | {mdc(e['effects'].get('成型期',''))} | {mdc(e['effects'].get('扩张期',''))} | {mdc(e['effects'].get('鼎盛期',''))} |\n")
    for e in eras:
        if e['notes']: o.append(f"- **{e['name']}** 备注：{mdc('；'.join(e['notes']))}\n")
    o.append("\n## 节点类型（共 14 种）\n")
    o.append("| 节点 | 英文 | 引语 | 作用/说明 |\n|---|---|---|---|\n")
    for n in nodes:
        desc = n['description'] + ('；' + '；'.join(n['notes']) if n.get('notes') else '')
        o.append(f"| {n['name']} | {mdc(n['name_en'])} | {mdc(n['quote'])} | {mdc(desc)} |\n")
    o.append("\n- 刷新规则：几乎所有节点可消耗 1 缕【构想】刷新 1 次（每个节点限 1 次），刷新后类型必不与刷新前相同。险路恶敌、命运所指、去真存真等不可刷新/不可刷出。\n")
    o.append("- 纵向通路：开通/调整路径消耗构想；具体规则随分队/历史重构变化。\n\n")
    o.append("## 印象重建（仅常规行动生效）\n")
    o.append("下一步为【去伪存真】【诡意行商】【安全的角落】时可消耗【构想】进行“印象固化”。每次固化永久获得一条增益，最多 5 次；固化 5 次后可消耗【构想】执行一次“印象加深”，获得仅本次探索有效的加深效果（随机一条）。\n\n")
    for tab in imp:
        o.append(f"### {tab['node']}\n")
        o.append("| 阶段 | 效果 | 消耗构想 |\n|---|---|---|\n")
        for s in tab['solidify']:
            o.append(f"| 固化 {s['level']} | {mdc(s['effect'])} | {mdc(s['cost'])} |\n")
        for d in tab['deepen']:
            o.append(f"| 加深（随机） | {mdc(d['effect'])} | {mdc(d['cost'])} |\n")
        o.append("\n")
    o.append("## 去伪存真固定配方（14 条）\n")
    o.append("| 投入 | 产物 | 类型 |\n|---|---|---|\n")
    for r in craft:
        o.append(f"| {' + '.join(r['inputs'])} | {r['output']} | {'收藏品' if r.get('output_type')=='collectible' else '思绪'} |\n")
    o.append("\n- 解读：2 缕思绪 → 随机收藏品/护盾/希望；结果可能为「杂念横生 / 若有所悟 / 灵光乍现」。固有心愿/灵感/构想组合可拼合固定产物（含结局相关：纯白花瓣+无字地契→巴别塔誓言；绝望→拯救→停止）。\n\n")
    o.append("## 前瞻性投资系统（诡意行商）\n")
    o.append("| 历史最高投资额 | 奖赏 |\n|---|---|\n")
    for r in systems['investment_system']['rewards']:
        o.append(f"| {r['highest_investment']} | {mdc(r['reward'])} |\n")
    o.append("\n- 最高投资额达到 100 后可触发坎诺特“试探性碰碰商品”事件；第 4 层前进入 `ISW-SP 物权纠纷`，第 4 层及之后进入 `ISW-SP 叙事要约`。通关后商店商品免费，但坎诺特离开且本局后续诡意行商为空。\n\n")
    o.append("## 假说辑录与历史重构\n")
    hr = systems['hypothesis_records']
    o.append(f"- {hr['name']}：{hr['description']}\n")
    o.append(f"- 分数公式：{mdc(hr['score_formula'])}\n")
    o.append(f"- 货币：{hr['currency']}\n")
    o.append("- 假说辑录等级上限开放时间线：" + '；'.join(f"{x['date']} Lv{x['cap']}" for x in hr['level_caps_timeline']) + "。\n")
    o.append("- 历史重构：消耗【散佚迷思】点亮永久节点；除“讲述者的想象”类仅常规行动生效外，其余加成对本主题任何模式生效。含属性/探索/分队/讲述者的想象（五百翻页的笔记、三千往返的构筑、一万循环的通视）等分支；节点树表格与说明详见 PRTS 主页面原文（已存档 `raw/templates/萨卡兹的无终奇语.wiki`）。\n\n")
    o.append("## 机制调整摘要（相对往期）\n")
    o.append("- 新增「思绪/思维负荷」「印象重建」「年代」「诡谲断章」「深入探索」等系统。\n")
    o.append("- 4★ 招募不消耗希望；5★ 招募/进阶希望变为 2/1 点。\n")
    o.append("- 目标生命有上限；护盾可抵消生命降低；指挥等级提升增加生命上限/负荷临界点。\n")
    o.append("- 前瞻性投资系统余额不跨主题互通，奖赏表见上。\n")
    o.append("- 宝箱/宝箱机器：普通宝箱击破 +2 源石锭；垂死羽兽治疗 +5；停滞巧械击破 +10（进入目标点偷 5）；迷珍飞械击破 +5（进入目标点偷 5）。\n")
    o.append("- 年代之刺/饮泣之刺会持续释放“年代印痕”（凋亡损伤）；拆除年代之刺掉落 1 缕构想，饮泣之刺掉落 3 缕构想。\n")
    o.append("- 「门」被击败会带走最后部署的干员（进入先行一步状态）；「窗」被击败会结束当前年代并进入繁荣年代；恐卡兹被击倒会原地生成恐卡兹（若带恐卡兹标记）。\n")
    (D/'02_mechanics.md').write_text(''.join(o), encoding='utf-8')

    # ---------------- 03 endings ----------------
    o = []
    o.append("# 结局与解锁路线\n\n")
    o.append("本主题共有 5 个编号结局，另有 1 个隐藏层失败/死亡分支「无迹可寻」。结局解锁看「区域」推进与结局藏品；Boss 关卡与条件如下。\n\n")
    o.append("## 速览\n")
    o.append("| # | 结局 | 英文 | 关卡 | Boss | 关键条件 |\n|---|---|---|---|---|---|\n")
    for e in endings:
        if not isinstance(e['id'], int):
            o.append(f"| 隐藏 | {e['title_cn']} | {e['title_en']} | {', '.join(e['boss_stage_titles'])} | {', '.join(e['bosses'])} | {mdc(e['condition'])} |\n")
        else:
            o.append(f"| {e['id']} | {e['title_cn']} | {e['title_en']} | {', '.join(e['boss_stage_titles'])} | {', '.join(e['bosses'])} | {mdc(e['condition'])} |\n")
    o.append("\n")
    for e in endings:
        o.append(f"\n## {'Ending 0'+str(e['id']) if isinstance(e['id'],int) else '隐藏分支'}：{e['title_cn']} / {e['title_en']}\n")
        if e.get('subtitle'):
            o.append(f"- 副标题/档案标题：{e['subtitle']}")
            if e.get('tab_title'): o.append(f"；折叠标题：{e['tab_title']}")
            o.append("\n")
        o.append(f"- 结局条件：{e['condition']}\n")
        o.append(f"- 结局关卡：{'、'.join(e['boss_stage_titles'])}\n")
        o.append(f"- Boss：{'、'.join(e['bosses'])}\n")
        if e.get('boss_notes'):
            for bn in e['boss_notes']: o.append(f"  - {bn}\n")
        if e.get('summary'): o.append(f"- 结局摘要：{e['summary']}\n")
        if e.get('quote'): o.append(f"- 主页面评价：{e['quote']}\n")
        if e.get('image_path'): o.append(f"- 结局 CG：`{e['image_path']}`\n")
        o.append("\n### 解锁步骤\n")
        for i, st in enumerate(e.get('unlock_steps', []), 1):
            o.append(f"{i}. {plain(st)}\n")
        if e.get('story_parts'):
            o.append("\n### 巫仪档案库·预言诗篇（剧情分段）\n")
            o.append("| PART | 标题 | 解锁/触发条件 |\n|---|---|---|\n")
            for p in e['story_parts']:
                o.append(f"| {p['part']} | {mdc(p['title'])} | {mdc(p['requirement'])} |\n")
        o.append(f"\n- 来源：{e['source']}\n")
    (D/'03_endings.md').write_text(''.join(o), encoding='utf-8')

    # ---------------- 04 events ----------------
    o = []
    o.append("# 事件一览（全部 50 条 / 263 个选项 / 236 个场景）\n\n")
    o.append("说明：`type` 为事件节点类型；`floors` 为 PRTS 标注的可出现层数（I~VI）；每个事件的 `scenes[]` 顺序与 wikitext 一致，场景 0 为首场景，后续为分支/结果场景。选项字段：`label` 选项文字，`result` 结果，`requirement` 出现条件，`dest` 目标场景序号。\n\n")
    o.append("## 事件索引\n")
    o.append("| # | 键 | 标题 | 类型 | 层数 | 场景 | 选项 |\n|---|---|---|---|---|---|---|\n")
    for i, e in enumerate(events, 1):
        o.append(f"| {i} | `{e['key']}` | {mdc(e['title'])} | {e['type']} | {mdc(e['floors'] or '—')} | {e['scene_count']} | {e['option_count']} |\n")
    o.append("\n")
    for i, e in enumerate(events, 1):
        o.append(f"\n## {i}. {e['title']}（`{e['key']}`）\n")
        o.append(f"- 类型：{e['type']} | 层数：{e['floors'] or '—'} | 图片：`{e['image']}` | 场景数：{e['scene_count']} | 选项数：{e['option_count']}\n")
        if e.get('notes'):
            for n in e['notes']: o.append(f"- 备注：{plain(n)}\n")
        for s in e['scenes']:
            tag = '首场景' if s['index'] == 0 else f"分支场景 {s['index']}"
            o.append(f"\n### 场景 {s['index']} · {s['label']}（{tag}）\n")
            if s.get('text'): o.append(f"{s['text']}\n")
            if s['options']:
                o.append("\n")
                for oi, opt in enumerate(s['options'], 1):
                    bits = []
                    if opt['mode']: bits.append(f"模式 `{opt['mode']}`")
                    if opt['icon']: bits.append(f"图标 `{opt['icon']}`")
                    if opt.get('iconId'): bits.append(f"iconId `{opt['iconId']}`")
                    if opt['dest']: bits.append(f"dest `{opt['dest']}`")
                    if opt['requirement']: bits.append(f"条件：{plain(opt['requirement'])}")
                    o.append(f"{oi}. **{opt['label'] or '（说明）'}** → {plain(opt['result']) or '—'}（{'；'.join(bits)}）\n")
            else:
                o.append("\n（无选项，场景结束）\n")
        o.append("\n")
    (D/'04_events.md').write_text(''.join(o), encoding='utf-8')

    # ---------------- 05 collectibles ----------------
    o = []
    o.append("# 收藏品一览（想象实体图鉴，共 296 件）\n\n")
    o.append("按 PRTS 分类排列。稀有度 0/1/2 对应普通/稀有/贵重；角标解释见 `01_overview.md`。图标位于 `assets/images/collectibles/{ID}.png`。\n\n")
    o.append("## 分类统计\n")
    o.append("| 分类 | 数量 | 编号范围 |\n|---|---|---|\n")
    cats = OrderedDict()
    for c2 in cols:
        cats.setdefault(c2['category'], []).append(c2)
    for cat, arr in cats.items():
        o.append(f"| {cat} | {len(arr)} | {arr[0]['id']}–{arr[-1]['id']} |\n")
    for cat, arr in cats.items():
        o.append(f"\n## {cat}（{len(arr)} 件）\n\n")
        o.append("| ID | 名称 | 稀有度 | 售价 | 角标 | 效果 | 描述 | 条件/获取/备注 |\n|---|---|---|---|---|---|---|---|\n")
        for c2 in arr:
            extra = []
            if c2.get('condition'): extra.append('条件：' + plain(c2['condition']))
            if c2.get('acquisition'): extra.append('获取：' + plain(c2['acquisition']))
            if c2.get('acquisition_method'): extra.append('获取方式：' + plain(c2['acquisition_method']))
            if c2.get('note'): extra.append('备注：' + plain(c2['note']))
            o.append(f"| {c2['id']} | {mdc(c2['name'])} | {c2['rarity']} | {mdc(c2['price'] or '—')} | {mdc(', '.join(c2['badges']))} | {mdc(c2['effect'])} | {mdc(c2['description'])} | {mdc('；'.join(extra))} |\n")
    (D/'05_collectibles.md').write_text(''.join(o), encoding='utf-8')

    # ---------------- 06 thoughts ----------------
    o = []
    o.append("# 思绪一览（佚散思维辑录，共 54 条）\n\n")
    o.append("分三类：遗愿 22、灵感 31、构想 1。字段：稀有度（★1~4）、道具稀有度（NORMAL/RARE/SUPER_RARE）、负荷、售价（源石锭）、效果、描述、条件/获取/备注。\n\n")
    groups = OrderedDict()
    for t in th: groups.setdefault(t['category'], []).append(t)
    for g, arr in groups.items():
        o.append(f"\n## {g}（{len(arr)} 条）\n\n")
        o.append("| 名称 | 稀有度 | 道具稀有度 | 负荷 | 售价 | 效果 | 描述 | 条件/获取/备注 |\n|---|---|---|---|---|---|---|---|\n")
        for t in arr:
            extra = []
            if t.get('condition'): extra.append('条件：' + plain(t['condition']))
            if t.get('acquisition'): extra.append('获取：' + plain(t['acquisition']))
            if t.get('note'): extra.append('备注：' + plain(t['note']))
            o.append(f"| {mdc(t['name'])} | {t['rarity']} | {mdc(t['item_rarity'])} | {t['load']} | {mdc(t['price'] or '—')} | {mdc(t['effect'])} | {mdc(t['description'])} | {mdc('；'.join(extra))} |\n")
    o.append("\n## 记忆/图标\n\n图标位于 `assets/images/thoughts/{名称}.png`（文件名保留中文）。\n")
    (D/'06_thoughts.md').write_text(''.join(o), encoding='utf-8')

    # ---------------- 07 stages ----------------
    o = []
    o.append("# 关卡一览（共 78 个，含 1 个 PRTS 无页面隐藏关卡）\n\n")
    o.append("数据来自 `关卡一览/活动关卡` 的「萨卡兹的无终奇语」表与 77 个关卡页。每个关卡含：分类/层数、普通信息、紧急作战（突袭信息）、敌方情报（按难度/模式分组）、地图装置、年代之刺速查、基础敌人数量速查、地图预览路径。\n\n")
    o.append("## 分类统计\n")
    o.append("| 分类 | 数量 |\n|---|---|\n")
    for k, v in Counter(s['category'] for s in stages).items(): o.append(f"| {k} | {v} |\n")
    order = ['一般作战/紧急作战', '险路恶敌', '狭路相逢', '鸭爵与雇员', '特殊挑战', '坎诺特的挑战']
    for cat in order:
        arr = [s for s in stages if s['category'] == cat]
        if not arr: continue
        o.append(f"\n## {cat}（{len(arr)}）\n")
        for s in arr:
            n = s.get('normal') or {}
            o.append(f"\n### {s['name'] or s['title']}（`{s['title']}`）\n")
            if s.get('missing_source_page'):
                o.append(f"- **PRTS 无页面**：{s.get('note','')}\n")
            o.append(f"- 代号/ID：`{s.get('code','')}` / `{s.get('id','')}` | 分类：{s['category']} | 层数：{s.get('floor','') or '—'} | 批次/角标：{s.get('expansion','base')}" + (" | 挑战性关卡(flag)" if s.get('challenge') else "") + (" | 受滚动先祖影响(bullseye)" if s.get('rolling_ancestor_variant') else "") + "\n")
            if s.get('image_path'): o.append(f"- 地图预览：`{s['image_path']}`\n")
            if n:
                o.append(f"- 难度：{n.get('difficulty','')} | 部署上限：{n.get('deploy_limit','')} | 初始COST：{n.get('initial_cost','')} | COST上限：{n.get('cost_limit','')} | 目标点耐久：{n.get('life_points','')} | 敌人数量：{mdc(n.get('enemy_count',''))} | 地图大小：{mdc(n.get('map_size',''))} | 最短用时：{mdc(n.get('min_time',''))}\n")
                o.append(f"- 关卡描述：{mdc(n.get('desc',''))}\n")
                if n.get('intel'): o.append(f"- 普通情报：{mdc(n['intel'])}\n")
                if n.get('special_terrain'): o.append(f"- 特殊地形效果：{mdc(n['special_terrain'])}\n")
            if s.get('era_thorns_quickcheck'): o.append(f"- 年代之刺速查（正常/天灾）：{mdc(s['era_thorns_quickcheck'])}\n")
            if s.get('enemy_count_quickcheck'): o.append(f"- 基础敌人数量速查（不含鸭爵/高普尼克/流泪小子/圆仔）：{mdc(s['enemy_count_quickcheck'])}\n")
            for em in s.get('emergency', []):
                o.append(f"- **{em.get('subtype','紧急作战')}**：难度 {em.get('difficulty','')}；{mdc(em.get('desc',''))}")
                if em.get('intel'): o.append(f"；情报：{mdc(em['intel'])}")
                o.append("\n")
            eg = s.get('enemy_groups', [])
            if eg:
                o.append("\n**敌方情报**\n\n")
                for g in eg:
                    if len(eg) > 1 or g['group'] != 'default':
                        o.append(f"\n*分组：{g['group']}*\n\n")
                    o.append("| 槽位 | 敌人 | 显示名 | 数量 | 数量下限 | 级别 | 统计 |\n|---|---|---|---|---|---|---|\n")
                    for en in g['enemies']:
                        stats = '；'.join(f"{k} {v}" for k, v in en.get('stats', {}).items() if k not in ('数量','数量下限','级别','显示名'))
                        o.append(f"| {en['slot']} | {mdc(en['name'])} | {mdc(en.get('display_name',''))} | {mdc(en.get('count',''))} | {mdc(en.get('min_count',''))} | {mdc(en.get('level',''))} | {mdc(stats)} |\n")
            if s.get('devices'):
                o.append("\n**地图装置**\n\n")
                o.append("| 装置名称 | 等级 | 技能 | 备注/其他字段 |\n|---|---|---|---|\n")
                for d in s['devices']:
                    others = '；'.join(f"{k}={v}" for k, v in d.items() if k not in ('装置名称','装置等级','装置技能','_section'))
                    o.append(f"| {mdc(d.get('装置名称',''))} | {mdc(d.get('装置等级',''))} | {mdc(d.get('装置技能',''))} | {mdc(others)} |\n")
    (D/'07_stages.md').write_text(''.join(o), encoding='utf-8')

    # ---------------- 08 quick reference ----------------
    o = []
    o.append("# 速查表\n\n")
    o.append("## 结局速查\n")
    o.append("| # | 结局 | 关卡 | Boss | 条件要点 |\n|---|---|---|---|---|\n")
    for e in endings:
        o.append(f"| {e['id']} | {e['title_cn']} / {e['title_en']} | {', '.join(e['boss_stage_titles'])} | {', '.join(e['bosses'])} | {mdc(e['condition'])} |\n")
    o.append("\n## 固定解读配方\n")
    o.append("| 投入 | 产物 |\n|---|---|\n")
    for r in craft: o.append(f"| {' + '.join(r['inputs'])} | {r['output']} |\n")
    o.append("\n## 年代速查\n")
    o.append("| 年代 | 持续 | 成型期 | 扩张期 | 鼎盛期 |\n|---|---|---|---|---|\n")
    for e in eras:
        o.append(f"| {e['name']} | {e['duration']} | {mdc(e['effects'].get('成型期',''))} | {mdc(e['effects'].get('扩张期',''))} | {mdc(e['effects'].get('鼎盛期',''))} |\n")
    o.append("\n## 关卡速查（78 个）\n")
    o.append("| 分类 | 层 | 关卡名 | 代号 | ID | 敌人数量 | 地图 | 年代之刺 | 基础敌人数 | 批次 |\n|---|---|---|---|---|---|---|---|---|---|\n")
    for s in stages:
        n = s.get('normal') or {}
        o.append(f"| {s['category']} | {s.get('floor','') or '—'} | {mdc(s['name'] or s['title'])} | {mdc(s.get('code',''))} | `{s.get('id','')}` | {mdc(n.get('enemy_count',''))} | {mdc(n.get('map_size',''))} | {mdc(s.get('era_thorns_quickcheck',''))} | {mdc(s.get('enemy_count_quickcheck',''))} | {s.get('expansion','base')} |\n")
    o.append("\n## 收藏品按分类速查（编号+名称）\n")
    for cat, arr in cats.items():
        o.append(f"\n### {cat}\n")
        o.append('、'.join(f"{x['id']} {x['name']}" for x in arr) + "\n")
    o.append("\n## 思绪速查\n")
    for g, arr in groups.items():
        o.append(f"\n### {g}（{len(arr)}）\n")
        o.append('、'.join(f"{t['name']}（★{t['rarity']}/负荷{t['load']}）" for t in arr) + "\n")
    o.append("\n## 分队速查\n")
    o.append("| ID | 分队 | 效果 | 解锁 |\n|---|---|---|---|\n")
    for s in squads: o.append(f"| {s['id']} | {mdc(s['name'])} | {mdc(s['effect'])} | {mdc(s['unlock'])} |\n")
    o.append("\n## 月度讲述者速查\n")
    o.append("| 月份 | 标题 | 讲述者 | 初始收藏品 | 任务 |\n|---|---|---|---|---|\n")
    for n in narrs:
        o.append(f"| {n['month']} | {mdc(n['title'])} / {mdc(n['title_en'])} | {n['operator']} | {', '.join(c2['name'] for c2 in n['initial_collectibles'])} | {mdc(n['task'])} |\n")
    (D/'08_quick_reference.md').write_text(''.join(o), encoding='utf-8')

    # ---------------- 09 narrators & deep ----------------
    o = []
    o.append("# 月度讲述者与深入探索\n\n")
    o.append("## 月度讲述者（2024-07 ~ 2025-02）\n")
    for n in narrs:
        o.append(f"\n### {n['month']} {n['title']} / {n['title_en']}\n")
        o.append(f"- 讲述者：{n['operator']}\n- 引语：{n['quote']}\n- 初始状态：" + '，'.join(f'{k}={v}' for k,v in n['initial_state'].items()) + "\n")
        o.append(f"- 初始收藏品：{', '.join(c2['id']+' '+c2['name'] for c2 in n['initial_collectibles']) or '—'}\n")
        o.append(f"- 分队限制：{', '.join(s['name'] for s in n['restricted_squads']) or '无'}\n")
        o.append(f"- 初始招募券职业：{', '.join(n['recruit_classes']) or '—'}\n")
        o.append(f"- 委托任务：{n['task']}；报酬：{', '.join(r['name']+'×'+str(r['amount']) for r in n['rewards'])}\n")
    o.append("\n## 深入探索（内容拓展Ⅲ，2025-03-07）\n")
    o.append("初始状态不计初始收藏品/固定分队/历史重构影响；无特殊声明时按最低难度、敌人难度+0 计算。共 4 章 12 个条目。\n\n")
    o.append("| 章节 | 条目 | 调查目标 | 初始招募 | 初始收藏品ID | 可用分队 | 特殊环境 | 报酬 |\n|---|---|---|---|---|---|---|---|\n")
    for d in deep:
        env = d['special_environment'].replace('\n','；')
        o.append(f"| {mdc(d['chapter'])} | {mdc(d['name'])} | {mdc(d['goal'])} | {mdc(d['recruit_restriction'])} | {mdc(','.join(d['initial_collectible_ids']))} | {mdc(d['squad_restriction'])} | {mdc(env)} | {mdc(', '.join(r['name']+'×'+str(r['amount']) for r in d['rewards']))} |\n")
    o.append("\n- 章节解锁：Chapter.1 初始解锁；后续章节需完成上一章任意一个调查条目的调查目标。\n")
    (D/'09_narrators_and_deep_exploration.md').write_text(''.join(o), encoding='utf-8')

    print('docs written:', sorted(p.name for p in D.glob('*.md')))

if __name__ == '__main__':
    main()
