#!/usr/bin/env python3
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent
JD = ROOT / 'data' / 'json'
DOCS = ROOT / 'docs'
DOCS.mkdir(exist_ok=True)

def load(name):
    return json.loads((JD / name).read_text(encoding='utf-8'))

def esc(s):
    if s is None: return ''
    return str(s).replace('|', '\\|').replace('\n', '<br>')

meta = load('meta.json'); mech = load('mechanics.json')
events = load('events.json'); cols = load('collectibles.json'); stages = load('stages.json')
endings = load('endings.json'); symbols = load('symbols.json'); deep = load('deep_exploration.json')
monthly = load('monthly_mappings.json'); regions = load('regions.json'); diff = load('difficulty.json')
squads = load('squads.json'); eco = load('ecology_rewards.json'); enemies = load('enemies.json')

def write(name, text):
    (DOCS / name).write_text(text.rstrip() + '\n', encoding='utf-8')

# ---------------- 01 overview ----------------
L = []
L.append('# IS3「水月与深蓝之树 / Mizuki & Caerula Arbor」总览\n')
L.append(f"- 主题中文名：**{meta['theme_cn']}**")
L.append(f"- 主题英文名：**{meta['theme_en']}**（副标题 {meta['subtitle']}）")
L.append(f"- 编号：**{meta['abbrev']}**")
L.append(f"- 国服上线：{meta['cn_release']}；国服结束：{meta['cn_end']}；最终内容更新：{meta['final_update_cn']}")
L.append(f"- 解锁条件：{meta['unlock']}")
L.append(f"- PRTS 主页面：{meta['prts_url']}\n")
L.append('## 数据规模\n')
L.append('| 项目 | 数量 | 说明 |')
L.append('|---|---:|---|')
rows = [
 ('事件','events',meta['counts']['events'],'事件一览全部 53 个事件（含隐藏/结局相关）'),
 ('事件场景','event_scenes',meta['counts']['event_scenes'],'ISEvent/scene 总数，含开始与全部结局分支'),
 ('事件选项（全部场景）','event_options_all_scenes',meta['counts']['event_options_all_scenes'],'ISEvent/choose 总数（含结果分支里的后续选项）'),
 ('收藏品','collectibles',meta['counts']['collectibles'],'生物制品陈设 No.001–No.262（含支援道具、遭诅古物、叙事珍奇、尘封遗物）'),
 ('关卡','stages',meta['counts']['stages'],'一般/紧急 37、险路恶敌 13、鸭爵与雇员 5、特殊挑战 3、坎诺特的挑战 2'),
 ('敌人条目','stage_enemy_entries',meta['counts']['stage_enemy_entries'],'各关卡敌方情报出现次数合计'),
 ('去重敌人','unique_enemies',meta['counts']['unique_enemies'],'按敌人名称去重'),
 ('结局','endings',meta['counts']['endings'],'4 个结局（含结局剧情分段）'),
 ('区域','regions',meta['counts']['regions'],'5 个常规区域 + 2 个隐藏/结局层'),
 ('难度','difficulties',meta['counts']['difficulties'],'浪静风平 + 波涛迭起·0~18'),
 ('探索分队','squads',meta['counts']['squads'],'共 13 个分队'),
 ('启示','inspirations',meta['counts']['inspirations'],'符号认知·启示'),
 ('基础排异反应','rejections_base',meta['counts']['rejections_base'],'符号认知·排异反应'),
 ('组合排异反应','rejections_combo',meta['counts']['rejections_combo'],'波涛迭起·17+ 取代基础排异反应'),
 ('大群的呼唤','calls',meta['counts']['calls'],'回响 8 种'),
 ('启示+','inspirations_plus',meta['counts']['inspirations_plus'],'深入探索限定（含普通慷慨 1 项）'),
 ('排异反应+','rejections_plus',meta['counts']['rejections_plus'],'深入探索限定'),
 ('深入探索条目','deep_exploration_entries',meta['counts']['deep_exploration_entries'],'Set 1–3 各 4 条'),
 ('追忆映射','monthly_mappings',meta['counts']['monthly_mappings'],'8 期月度小队'),
 ('生态谱系奖励等级','ecology_reward_levels',meta['counts']['ecology_reward_levels'],'Lv.1–170'),
 ('图片','images_in_manifest',meta['counts']['images_in_manifest'],'收藏品图标 262 + 关卡地图 60 + 结局 CG 4 + 符号 37'),
]
for label, _, n, note in rows:
    L.append(f'| {label} | {n} | {esc(note)} |')
L.append('\n## 主题特色\n')
L.append('- **灯火值（0–100）** 决定进入新区域时「深入海洋」掷骰检定的结果区间：灯火越高越容易获得**启示**，越低越容易获得**排异反应**。')
L.append('- **符号认知**：启示（队伍增益，7 种）、排异反应（单干员减益，基础 4 种 + 组合 6 种）、大群的呼唤（本层全局效果，8 种回响）。')
L.append('- **护盾值** 取代临时生命值；**钥匙** 用于开漂流秘匣、事件选项与深入探索；**骰子** 初始为六面骰，可升级/消耗掷骰次数。')
L.append('- **难度**：浪静风平（故事/简单）+ 波涛迭起·0~18 进阶扩展难度；波涛迭起及以上可解锁收藏品；16+ 加入「进化、改良基因（组）」与 No.262 养育者基因种；17+ 启用组合排异反应。')
L.append('- **路线与结局**：3 个常规结局 + 1 个内容拓展Ⅱ结局，详见 `03_endings.md`。\n')
L.append('## 区域一览\n')
L.append('| 层级 | 区域 | 隐藏 | 节点长度 | 最大分支 | 节点排布 | 落败文案（部分） |')
L.append('|---|---|---|---:|---:|---|---|')
for r in regions:
    L.append(f"| {r['floor']} | {r['name']} | {'是' if r['is_hidden'] else '否'} | {r['node_length']} | {r['max_branches']} | {esc(r['node_layout'])} | {esc(r['lose_text'])} |")
L.append('\n## 结局速览\n')
L.append('| # | 结局 | 最终关卡 | 最终 Boss | 概要条件 |')
L.append('|---:|---|---|---|---|')
for e in endings:
    L.append(f"| {e['id']} | {e['name']} / {e['name_en']} | {e['boss_stage']} | {e['boss_enemy']} | {esc(e['condition'])} |")
L.append('\n## 文档与数据导航\n')
L.append('- `02_mechanics.md`：初始值、难度、分队、开局奖励、掷骰表、区域与模式概览')
L.append('- `03_endings.md`：四结局条件、Boss、解锁步骤、关键收藏品与剧情分段')
L.append('- `04_events.md`：全部 53 个事件（所有场景、选项、结果与分支）')
L.append('- `05_collectibles.md`：全部 262 个收藏品（分组、稀有度、效果、获取/条件）')
L.append('- `06_stages.md`：全部 60 个关卡（分类、层数、数值、描述、情报、敌人、装置、紧急作战）')
L.append('- `07_quick_reference.md`：速查表与文件清单')
L.append('- `08_symbols_and_deep_exploration.md`：启示/排异/回响详解、深入探索、追忆映射、生态谱系')
L.append('- 结构化数据：`data/json/*.json`；CSV：`data/csv/*.csv`；原始维基文本：`raw/`；图片：`assets/images/`（见 `manifest.json`）')
L.append('\n## 数据来源\n')
for s in meta['sources']:
    L.append('- ' + s)
L.append('\n所有结构化文件由 `raw/` 下归档的 PRTS 中文维基文本解析生成；数值/文本最终以游戏内为准。')
write('01_overview.md', '\n'.join(L))

# ---------------- 02 mechanics ----------------
L = []
L.append('# IS3 机制与准备阶段\n')
L.append('## 初始状态值\n')
L.append('| 项目 | 数值 |')
L.append('|---|---:|')
for k, v in mech['initial_values'].items():
    L.append(f'| {k} | {v} |')
L.append('\n## 游戏难度（浪静风平 + 波涛迭起·0~18）\n')
L.append('难度为进阶式扩展难度：从波涛迭起·0 开始，通关一个难度等级解锁下一级。仅波涛迭起及以上结算后可解锁收藏品。')
L.append('\n| 难度 | 副标题 | 等级 | 追加条件 | 敌人难度 | 累计得分倍率 |')
L.append('|---|---|---:|---|---|---|')
for d in diff:
    ed = d['enemy_difficulty'] + (('（强化：' + d['enemy_difficulty_upgrade'] + '）') if d.get('enemy_difficulty_upgrade') else '')
    L.append(f"| {d['name']} | {esc(d['subtitle'])} | {d['level']} | {esc(d['condition'])} | {esc(ed)} | {d['score_multiplier']} |")
L.append('\n说明：敌人难度按进入新区域时（含第 1 层，不含绀碧摇篮）提升敌方攻击力与生命值；波涛迭起·17 的敌人难度栏同时标注 +20 与强化项 +25，18 同时标注 +20 与强化项 +30（PRTS 原表分两项显示）。\n')
L.append('## 深入海洋：掷骰检定表\n')
L.append('| 灯火值 | 灯火状态 | 骰点结果分布 | 符号认知结果 |')
L.append('|---|---|---|---|')
for d in mech['dice_check_table']:
    res = '；'.join(f'{k}: {v}' for k, v in d['results'].items())
    L.append(f"| {d['lantern']} | {d['lantern_state']} | {esc(res)} | {esc(d['symbol_cognition'])} |")
L.append('\n探索开始（位于第一层）时不会进行该检定。灯火越低，骰子检定整体结果越向不利方向发展。\n')
L.append('## 选择分队（13 个）\n')
L.append('| 分队 | 效果 | 解锁条件 |')
L.append('|---|---|---|')
for s in squads:
    L.append(f"| {esc(s['name'])} | {esc(s['effect'])} | {esc(s['unlock'])} |")
L.append('\n## 行动奖励（8 选 3，再选其一）\n')
L.append('若上一次行动至少通过两层则触发，以下 8 个选项中随机出现 3 个：\n')
L.append('| 奖励 | 效果 | 图标 |')
L.append('|---|---|---|')
for b in mech['start_buffs']:
    L.append(f"| {b['name']} | {esc(b['effect'])} | {b['icon']} |")
L.append('\n## 招募组合（4 种）\n')
L.append('| 组合 | 招募券 | 说明 |')
L.append('|---|---|---|')
for r in mech['recruit_combos']:
    L.append(f"| {r['name']} | {'、'.join(r['vouchers'])} | {esc(r['desc'])} |")
L.append('\n## 核心机制说明\n')
for n in mech['notes']:
    L.append('- ' + n)
L.append('\n## 主题更新记录\n')
L.append('| 日期 | 更新 | 内容 |')
L.append('|---|---|---|')
for u in mech['updates']:
    L.append(f"| {u['date']} | {esc(u['title'])} | {esc(u['details'])} |")
L.append('\n## 区域与节点\n')
L.append('本主题共有 5 个常规区域与 2 个隐藏/结局相关区域：\n')
for r in regions:
    L.append(f"### {r['floor']} · {r['name']}{'（隐藏）' if r['is_hidden'] else ''}\n")
    L.append(f"- 描述：{r['description']}")
    L.append(f"- 基础节点长度：{r['node_length']}；最大分支数：{r['max_branches']}")
    L.append(f"- 节点排布：{r['node_layout']}")
    if r['lose_text']:
        L.append(f"- 浪离灯熄（联系中断）：{r['lose_text']}")
    if r['entry_route']:
        L.append(f"- 进入方式：{r['entry_route']}")
    L.append('')
L.append('## 事件节点类型\n')
L.append('- 作战（COMBAT OPS.）、紧急作战（EMERGENCY OPS.）、险路恶敌（DREADFUL FOE）')
L.append('- 不期而遇（ENCOUNTER）、安全的角落（SAFE HOUSE）、兴致盎然（DOWNTIME RECREATION）、得偿所愿（ENCOUNTER）')
L.append('- 风雨际会、紧急运输、误入奇境、地区委托（内容拓展新增）')
L.append('- 隐藏/特殊：藏宝港湾、宝箱之舞、狗眼婆娑、鸭力测试、打发时间、工作热情、商业帝国、狂徒妄念、骑士仍在、开端、深蓝之心、赞歌、深蓝仪式、升华、愚者之心、敬奉火焰等（见事件一览）。')
L.append('\n## 指挥等级\n')
L.append('| 等级 | 升级需求经验 | 等级效果 | 携带干员数量 | 生命值上限 |')
L.append('|---:|---:|---|---|---|')
for row in [
 ('1','10','——','——','——'),('2','24','希望+4/+4','——','——'),('3','36','希望+4/+4','——','+1'),
 ('4','40','希望+5/+5','——','——'),('5','55','希望+6/+6','——','——'),('6','65','希望+6/+6','数量+1','+1'),
 ('7','70','希望+6/+6','——','——'),('8','75','希望+7/+7','——','——'),('9','80','希望+8/+8','数量+1','+1'),
 ('10','80（灰色）','希望+8/+8','数量+1','+1'),
 ('11（以人为本分队 + 认知塑造「万众一心」）','——','希望+15/+15','数量+2','+5')]:
    L.append('| ' + ' | '.join(row) + ' |')
L.append('\n注意：目标生命值存在上限（初始上限相关成长见上表 3/6/9/10 级各 +1；以人为本分队点亮「万众一心」后可至 11 级并 +5 上限）；战斗不再拥有临时生命值，改为消耗性「护盾值」。')
write('02_mechanics.md', '\n'.join(L))

# ---------------- 03 endings ----------------
L = []
L.append('# IS3 结局一览（含解锁路线与剧情分段）\n')
L.append('本主题共 4 个结局。结局 1 可直接达成；结局 2、3 需要先完成前置结局解锁对应事件与收藏品；结局 4 在【内容拓展·Ⅱ】后开放。\n')
for e in endings:
    L.append(f"## Ending {e['id']}：{e['name']}（{e['name_en']}）\n")
    L.append(f"- **最终关卡**：{e['boss_stage']}")
    L.append(f"- **最终 Boss**：{e['boss_enemy']}（{e['boss']}）")
    L.append(f"- **达成条件（PRTS 原文）**：{e['condition']}")
    L.append(f"- **前置结局**：{'、'.join('Ending '+str(x) for x in e['prerequisite_endings']) if e['prerequisite_endings'] else '无'}")
    L.append(f"- **关键收藏品**：{'、'.join(e['key_collectibles']) if e['key_collectibles'] else '无'}")
    L.append(f"- **结局文案**：{e['flavor']}")
    if e.get('image_path'):
        L.append(f"- **结局 CG**：`{e['image_path']}`（{e.get('image_url','')}）")
    L.append('\n### 解锁步骤\n')
    for i, st in enumerate(e['unlock_steps'], 1):
        L.append(f'{i}. {st}')
    if e.get('prts_route_text'):
        L.append('\n### PRTS 区域页面路线原文（清洗后）\n')
        L.append(e['prts_route_text'])
    L.append('\n### 结局剧情分段（刻时碑林）\n')
    if e['story_parts']:
        for p in e['story_parts']:
            L.append(f"- **PART {p['part']}：{p['title']}** — 解锁条件：{p['unlock_condition']}")
        L.append('\n> 剧情正文已收录于 `data/json/endings.json` 的 `story_parts[].text`。')
    else:
        L.append('（无分段记录）')
    L.append('')
write('03_endings.md', '\n'.join(L))

# ---------------- 04 events ----------------
L = []
L.append('# IS3 事件一览（全部 53 事件 / 所有选项与结果分支）\n')
L.append('说明：`Scene 0` 为事件开始场景；`dest` 为点击选项后跳转的场景索引（从 0 开始，0 表示开始场景/循环；无 dest 表示该选项在当前场景结束事件）。带 `desc` 模式（无选项文本）的行是 PRTS 事件模板中的提示/信息行。\n')
L.append('| # | 事件 | 类型 | 可遇层级 | 场景数 | 首场景选项数 |')
L.append('|---:|---|---|---|---:|---:|')
for e in events:
    L.append(f"| {e['number']} | {esc(e['title'])} | {e['type']} | {e['floors'] or '随触发条件'} | {len(e['scenes'])} | {len(e['options'])} |")
L.append('')
def fmt_opt(o, scenes):
    lab = o['label'] or '（提示/特殊选项）'
    mode = o.get('mode','')
    s = f"- **{esc(lab)}** `[{mode}]`"
    if o.get('icon'): s += f" icon={o['icon']}"
    if o.get('desc'): s += f"：{esc(o['desc'])}"
    if o.get('extra'): s += f"；备注：{esc(o['extra'])}"
    if o.get('subChoose'): s += f"；subChoose={o['subChoose']}"
    if o.get('dest','') != '':
        di = o.get('dest_index')
        if di is not None and di < len(scenes):
            s += f" → dest={o['dest']}（Scene {di}「{esc(scenes[di]['nav'])}」）"
        else:
            s += f" → dest={o['dest']}（目标场景未在模板中找到）"
    else:
        s += " → 结束/无跳转"
    return s
for e in events:
    L.append(f"## No.{e['number']} {e['title']}\n")
    L.append(f"- 类型：**{e['type']}**｜可遇层级：**{e['floors'] or '（无固定层级/由事件条件触发）'}**｜key：`{e['key']}`｜场景数：{len(e['scenes'])}")
    if e['notes']:
        L.append('- 备注：' + ' / '.join(esc(n) for n in e['notes']))
    L.append(f"- 事件描述：{e['description']}\n")
    for sc in e['scenes']:
        L.append(f"### Scene {sc['index']} · {sc['nav']}\n")
        if sc['index'] > 0:
            L.append(f"- 场景名：{sc['name']}（结局分支）")
        if sc.get('etype') or sc.get('floor'):
            L.append(f"- scene 属性：etype={sc.get('etype','')} floor={sc.get('floor','')}")
        if sc.get('notes'):
            L.append('- 场景备注：' + ' / '.join(esc(n) for n in sc['notes']))
        L.append(f"- 文本：{sc['text'] or '（无）'}")
        if sc['options']:
            L.append('- 选项：')
            for o in sc['options']:
                L.append('  ' + fmt_opt(o, e['scenes']))
        else:
            L.append('- 选项：无（场景终止）')
        L.append('')
write('04_events.md', '\n'.join(L))

# ---------------- 05 collectibles ----------------
L = []
L.append('# IS3 收藏品图鉴（生物制品陈设 No.001–No.262）\n')
L.append(f"共 **{len(cols)}** 个收藏品。稀有度：0=低（基础售价 8 源石锭）、1=中（12）、2=高（16）。PRTS 提示：售价为按稀有度推断的理论售价，部分收藏品不会在诡意行商出售。角标：`notrade_rogue_2`=不可在风雨际会交换、`stack`=可叠加计数、`oneoff`=一次性、`curse`=遭诅古物。\n")
rlabel = {'0':'低(0)','1':'中(1)','2':'高(2)'}
groups = []
for c in cols:
    if not groups or groups[-1][0] != c['group']:
        groups.append((c['group'], []))
    groups[-1][1].append(c)
for g, items in groups:
    L.append(f"## {g}（{len(items)} 项）\n")
    L.append('| ID | 名称 | 稀有度 | 售价 | 效果 | 条件/获取 | 角标 |')
    L.append('|---|---|---|---:|---|---|---|')
    for c in items:
        cond = c['condition'] or ''
        acq = c['acquisition'] or ''
        extra = ' / '.join(x for x in [
            ('条件：' + cond) if cond else '',
            ('获取：' + acq) if acq else '',
            ('备注：' + c['notes']) if c['notes'] else '',
        ] if x)
        L.append(f"| {c['id']} | {esc(c['name'])} | {rlabel.get(c['rarity'], c['rarity'])} | {c['price']} | {esc(c['effect'])} | {esc(extra)} | {', '.join(c['badges'])} |")
    L.append('')
L.append('## 图片\n')
L.append('每个收藏品对应 `assets/images/collectibles/<ID>.png`，来源 URL 见 `assets/images/manifest.json`；`collectibles.json` 中同时包含 `image_path` 与 `image_url`。')
write('05_collectibles.md', '\n'.join(L))

# ---------------- 06 stages ----------------
L = []
L.append('# IS3 关卡一览（60 关）\n')
L.append(f"共 **{len(stages)}** 个关卡：一般作战/紧急作战 37（含 5 个内容拓展Ⅱ新增）、险路恶敌 13（含 1 个内容拓展Ⅱ新增）、鸭爵与雇员 5、特殊挑战 3、坎诺特的挑战 2。\n")
L.append('## 关卡总表\n')
L.append('| 分类 | 层级 | 关卡 | 代号 | ID | 敌人数量 | 部署上限 | 地图大小 | 最短用时 | 紧急 | DLC |')
L.append('|---|---|---|---|---|---:|---:|---|---|---|')
for s in stages:
    n = s['normal']
    L.append(f"| {s['category']} | {s['floor'] or '—'} | {esc(s['title'])} | {s['code']} | `{s['id']}` | {n.get('enemy_count','')} | {n.get('deploy_limit','')} | {n.get('map_size','')} | {n.get('min_time','')} | {'有' if s['emergency'] else '—'} | {s['dlc'] or ''} |")
L.append('')
# group by category
cat_order = []
for s in stages:
    if s['category'] not in cat_order:
        cat_order.append(s['category'])
for cat in cat_order:
    L.append(f"## {cat}\n")
    for s in [x for x in stages if x['category'] == cat]:
        n = s['normal']
        L.append(f"### {s['title']}" + (f"（内容拓展{s['dlc']}）" if s['dlc'] else '') + "\n")
        L.append(f"- 层级：**{s['floor'] or '无固定层级'}**｜分类：{s['category']}｜关卡 ID：`{s['id']}`｜PRTS：{s['prts_url']}")
        L.append(f"- 普通：部署上限 {n.get('deploy_limit','')}｜初始 COST {n.get('initial_cost','')}｜COST 上限 {n.get('cost_limit','')}｜目标点耐久 {n.get('life_points','')}｜敌人数量 {n.get('enemy_count','')}｜地图 {n.get('map_size','')}｜最短用时 {n.get('min_time','')}")
        if n.get('terrain_tag'): L.append(f"- 地形 tag：`{n['terrain_tag']}`")
        if n.get('special_terrain'): L.append(f"- 普通特殊地形：{n['special_terrain']}")
        if n.get('desc'): L.append(f"- 关卡描述：{n['desc']}")
        if n.get('intel'): L.append(f"- 普通情报：{n['intel']}")
        if s['emergency']:
            for em in s['emergency']:
                L.append(f"- **{em['subtype']}**：难度 {em['difficulty']}；{em['desc']}" + (f"；情报：{em['intel']}" if em.get('intel') else '') + (f"；特殊地形：{em['special_terrain']}" if em.get('special_terrain') else ''))
        if s['enemies']:
            e_parts = []
            for e in s['enemies']:
                t = e['name']
                if e.get('count') or e.get('min_count'):
                    t += f" ×{e['count']}" + (f"(≥{e['min_count']})" if e.get('min_count') else '')
                e_parts.append(t)
            L.append(f"- 敌人（{len(s['enemies'])} 种）：{'；'.join(esc(x) for x in e_parts)}")
        if s['devices']:
            d_parts = [f"{d['name']}" + (f"（{d['skill']}）" if d.get('skill') else '') + (f"[{d['note']}]" if d.get('note') else '') for d in s['devices']]
            L.append(f"- 装置：{'；'.join(esc(x) for x in d_parts)}")
        if s.get('image_path'):
            L.append(f"- 地图预览：`{s['image_path']}`")
        L.append('')
L.append('## 敌人出现索引\n')
L.append('| 敌人 | 出现关卡数 | 最大数量 | 出现关卡 |')
L.append('|---|---:|---:|---|')
for e in enemies:
    L.append(f"| {esc(e['name'])} | {len(e['stages'])} | {e['max_count'] if e['max_count'] is not None else ''} | {esc('、'.join(e['stages']))} |")
write('06_stages.md', '\n'.join(L))

# ---------------- 07 quick reference ----------------
L = []
L.append('# IS3 速查手册\n')
L.append('## 一句话答案\n')
L.append('- **IS3 是什么**：集成战略第三主题「水月与深蓝之树 / Mizuki & Caerula Arbor」，2022-09-27 上线，2023-06-01 完结，2025-02-20 集成回顾更新 3 个难度 + No.262 收藏品。')
L.append('- **多少内容**：53 事件（210 场景 / 266 选项）、262 收藏品、60 关卡、4 结局、7 区域、20 难度、13 分队、8 期追忆映射、12 深入探索条目、170 级生态谱系。')
L.append('- **如何解锁结局 2**：完成结局 1（波涛迭起+）→ 第 3 层末尾事件「狂徒妄念」拿【海潮的气息】→ 保持【猎潮的骑士】活到第 5 层 → 通关「命运的宠儿」。')
L.append('- **如何解锁结局 3**：完成结局 2（波涛迭起+）→ 事件「开端」选“决定潜入深海”得【主教的研究】→ 灯火≥20 时第 5 层末尾事件「深蓝之心」选“搜寻园林”得【深蓝之心】→ 持有通过第 5 层进入第 6 层 → 通关「大群所向」。')
L.append('- **如何解锁结局 4**：内容拓展Ⅱ后完成任一结局 + 完成结局 2 解锁「开端」→ 事件「开端」选“深蓝？！”得【深蓝回忆】→ 第 4–5 层事件「升华」取得【决心】【观望】【犹疑】之一（灯火≥50 可选观望、≥90 可选决心）→ 持有通过第 5 层进入第 6 层 → 通关「人之光辉」。\n')
L.append('## 结局速查\n')
L.append('| # | 结局 | 关卡 | Boss | 前置 |')
L.append('|---:|---|---|---|---|')
for e in endings:
    L.append(f"| {e['id']} | {e['name']}（{e['name_en']}） | {e['boss_stage']} | {e['boss_enemy']} | {', '.join('E'+str(x) for x in e['prerequisite_endings']) or '无'} |")
L.append('\n## 关键结局收藏品\n')
L.append('| 收藏品 | ID | 效果 | 获取 |')
L.append('|---|---|---|---|')
col_by_name = {c['name']: c for c in cols}
for nm in ['海潮的气息','荒诞命运','骑士骨血','退行的罗辛南特','主教的研究','深蓝之心','绝唱','深蓝回忆','深蓝之树','决心','观望','犹疑']:
    # names might include quotes
    cand = [c for c in cols if c['name'].strip('“”"') == nm or nm in c['name']]
    if cand:
        c = cand[0]
        L.append(f"| {esc(c['name'])} | {c['id']} | {esc(c['effect'])} | {esc(c['acquisition'] or c['condition'])} |")
    else:
        L.append(f'| {nm} | — | — | — |')
L.append('\n## 鲜为人知的细节 / 易错点\n')
L.append('- 收藏品 262 个中，No.209–214 为支援道具、No.215–221 为遭诅古物、No.222–226 叙事珍奇、No.227–237 泰拉之密、No.238–261 尘封遗物；No.262 养育者基因种为 2025-02-20 新增。')
L.append('- 灯火为 0（寂灭）时骰出 1–5 为“厄运缠身”：2 名未受影响干员产生排异反应；灯火 100（通明）时骰出 6–12 为“好运相随”：获得 1 个启示。')
L.append('- 波涛迭起·17+ 以 6 种组合排异反应取代 4 种基础排异反应；16+ 排异干员可“进化”，16 难度初始收藏品为 No.262。')
L.append('- 第 6 层「幽海丛林」必须分别持有【深蓝之心】（结局 3）或【决心/观望/犹疑】（结局 4）才能进入；第 5 层前须保持相应状态通过第 5 层。')
L.append('- 隐藏层「绀碧摇篮」通过「误入奇境」节点 → 事件「瞥视」选“试图清除溟痕”（消耗 1 钥匙）→ 选“或许你能为族群解决些许困难”进入；其险路恶敌随机为荒地群猎 / 寒灾之咒 / 险路勿近，通关后返回进入误入奇境时的区域。')
L.append('- 安全屋 / 兴致盎然 / 得偿所愿等特殊事件在 JSON 中 `floors` 为空（模板未写层级），类型已按 etype 标注。')
L.append('- 事件「升华」首屏先有一条 `desc` 模式提示行（“以下选项根据当前的灯火值进行显示”），随后列出【决心】【观望】【犹疑】三个选项；其出现条件见结局 4 路线与收藏品 No.239–241 的获取说明。\n')
L.append('## 文件清单\n')
L.append('```')
L.append('raw/                          PRTS wikitext 原始归档（主页面、事件一览、生物制品陈设、深蓝记录仪、深入探索、追忆映射、关卡一览节选、60 关卡页、html/ 渲染页）')
L.append('data/json/meta.json           主题信息、来源、计数')
L.append('data/json/events.json         53 事件 / 210 场景 / 266 选项、dest 映射、raw')
L.append('data/json/collectibles.json   262 收藏品')
L.append('data/json/stages.json         60 关卡（普通/紧急/敌人/装置）')
L.append('data/json/enemies.json        202 去重敌人索引')
L.append('data/json/endings.json        4 结局（条件/路线/剧情分段全文）')
L.append('data/json/symbols.json        启示7/排异基础4/组合6/呼唤8/启示+8/排异+4')
L.append('data/json/deep_exploration.json  12 深入探索条目')
L.append('data/json/monthly_mappings.json  8 期追忆映射')
L.append('data/json/regions.json        7 区域')
L.append('data/json/difficulty.json     20 难度')
L.append('data/json/squads.json         13 分队')
L.append('data/json/ecology_rewards.json  170 级生态谱系奖励')
L.append('data/json/mechanics.json      初始值、掷骰表、开局奖励、招募组合、更新记录、机制说明')
L.append('data/csv/*.csv               上述数据对应 CSV')
L.append('docs/01_overview.md … 08_symbols_and_deep_exploration.md')
L.append('assets/images/manifest.json   363 张图片清单（collectible 262 / stage 60 / ending 4 / symbol 37）')
L.append('```')
L.append('\n示例查询：')
L.append('```bash')
L.append('jq ".[] | select(.title==\\"悬高之葬\\")" data/json/events.json')
L.append('jq ".[] | select(.name|contains(\\"深蓝\\"))" data/json/collectibles.json')
L.append('jq ".[] | select(.boss_stage|contains(\\"人之光辉\\"))" data/json/endings.json')
L.append('```')
write('07_quick_reference.md', '\n'.join(L))

# ---------------- 08 symbols & deep ----------------
L = []
L.append('# IS3 符号认知、深入探索与追忆映射\n')
L.append('## 符号认知总表\n')
for key, title in [('inspirations','启示（7）'),('rejections_base','基础排异反应（4）'),('rejections_combo','组合排异反应（6，波涛迭起·17+）'),('calls','大群的呼唤（8）'),('inspirations_plus','启示+（深入探索，8 项含普通慷慨）'),('rejections_plus','排异反应+（深入探索，4）')]:
    L.append(f'### {title}\n')
    L.append('| ID | 名称 | 效果 | 备注 | 引言/描述 |')
    L.append('|---|---|---|---|---|')
    for r in symbols[key]:
        eff = r['effect']
        if key == 'rejections_combo':
            eff = ' = '.join(r.get('components',[])) + ' 效果叠加（单个组合排异反应）'
        L.append(f"| {r['id']} | {esc(r['name'])} | {esc(eff)} | {esc('；'.join(r['notes']))} | {esc(r['flavor'])} |")
    L.append('')
L.append('## 深入探索（内容拓展Ⅰ，12 条目）\n')
for d in deep:
    L.append(f"### {d['set']} · #{d['id']} {d['title']}\n")
    L.append(f"- 引言：{d['quote']}")
    st = d['initial_stats']
    L.append(f"- 初始状态：目标生命值 {st.get('life_points','')}｜希望 {st.get('hope','')}｜源石锭 {st.get('originium','')}｜可携带干员 {st.get('squad_limit','')}｜骰子 {st.get('dice','')}｜钥匙 {st.get('keys','')}")
    L.append(f"- 调查目标：{d['target']}")
    L.append(f"- 初始招募与干员：{d['recruit']}")
    L.append(f"- 初始持有收藏品：{'、'.join(c['id']+' '+c['name'] for c in d['initial_collectibles']) or '无'}")
    L.append(f"- 可用分队：{d['squads']}")
    L.append(f"- 特殊环境：{d['special_environment']}")
    L.append(f"- 调查报酬：{'；'.join(r['name']+' ×'+r['quantity'] for r in d['rewards'])}")
    L.append('')
L.append('## 追忆映射（8 期）\n')
for m in monthly:
    L.append(f"### {m['title']}（{m['operator']}）\n")
    L.append(f"- 引言：{m['quote']}")
    st = m['initial_stats']
    L.append(f"- 初始状态：目标生命值 {st.get('life_points','')}｜希望 {st.get('hope','')}｜源石锭 {st.get('originium','')}｜可携带干员 {st.get('squad_limit','')}｜骰子 {st.get('dice','')}｜钥匙 {st.get('keys','')}")
    if m['initial_collectible']:
        ic = m['initial_collectible']
        L.append(f"- 初始收藏品：No.{ic['id']} {ic['name']}（{ic['effect']}）")
    L.append(f"- 分队限制：{'、'.join(x['name']+('(ID '+x['id']+')') for x in m['squads'])}")
    L.append(f"- 初始招募券随机池：{'、'.join(m['vouchers'])}")
    L.append(f"- 委托任务：{m['mission']}")
    L.append(f"- 委托报酬：{'；'.join(r['name']+' ×'+r['quantity'] for r in m['rewards'])}")
    L.append('')
L.append('## 生态谱系奖励（Lv.1–170）\n')
L.append('| 等级 | 升至此级所需经验 | 奖励 | 数量 |')
L.append('|---:|---:|---|---:|')
for r in eco:
    L.append(f"| {r['level']} | {r['exp_per_level']} | {esc(r['item'])} | {r['quantity']} |")
L.append('\n说明：通过常规行动得分获得生机细胞提升等级；每解锁一个收藏品额外获得 25 生机细胞（受生态谱系等级限制）。')
write('08_symbols_and_deep_exploration.md', '\n'.join(L))

print('docs written:', sorted(p.name for p in DOCS.glob('*.md')))
