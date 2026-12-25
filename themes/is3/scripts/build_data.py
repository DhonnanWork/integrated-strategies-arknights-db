#!/usr/bin/env python3
"""Build structured IS3 data from raw PRTS wikitext."""
import re, json, csv
from pathlib import Path
from collections import Counter, OrderedDict
import parse_is3 as P
import parse_extra as E
from fetch_pages import safe

ROOT = Path(__file__).resolve().parent
RAW = ROOT / 'raw'
JD = ROOT / 'data' / 'json'
CD = ROOT / 'data' / 'csv'
JD.mkdir(parents=True, exist_ok=True)
CD.mkdir(parents=True, exist_ok=True)

def wjson(name, obj):
    (JD / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')

def wcsv(name, rows, fields=None):
    rows = list(rows)
    if not rows:
        return
    if fields is None:
        fields = list(rows[0].keys())
    with (CD / name).open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader(); w.writerows(rows)

main_wiki = (RAW / '水月与深蓝之树.wiki').read_text(encoding='utf-8')
events_wiki = (RAW / '水月与深蓝之树__事件一览.wiki').read_text(encoding='utf-8')
col_wiki = (RAW / '水月与深蓝之树__生物制品陈设.wiki').read_text(encoding='utf-8')
record_wiki = (RAW / '水月与深蓝之树__深蓝记录仪.wiki').read_text(encoding='utf-8')
deep_wiki = (RAW / '水月与深蓝之树__深入探索.wiki').read_text(encoding='utf-8')
monthly_wiki = (RAW / '水月与深蓝之树__追忆映射.wiki').read_text(encoding='utf-8')
stage_list_wiki = (RAW / 'stage_list_is3.wiki').read_text(encoding='utf-8')
manifest_path = ROOT / 'assets' / 'images' / 'manifest.json'
manifest = json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else []
man_index = {(m['type'], str(m['id'])): m for m in manifest}

# ---------------- collectibles ----------------
collectibles = P.parse_collectibles(col_wiki)
for c in collectibles:
    c['image_path'] = f"assets/images/collectibles/{c['id']}.png"
    c['image_url'] = man_index.get(('collectible', c['id']), {}).get('source_url', '')
col_by_id = {c['id']: c for c in collectibles}
wjson('collectibles.json', collectibles)

# ---------------- stages ----------------
stage_meta = P.parse_stage_list(stage_list_wiki)
stages = []
for m in stage_meta:
    fn = RAW / 'stages' / (safe(m['title']) + '.wiki')
    st = P.parse_stage(fn.read_text(encoding='utf-8'))
    st.update(m)
    st['title'] = m['title']
    st['name'] = st.get('name') or m['title'].split(' ', 1)[-1]
    st['prts_url'] = 'https://prts.wiki/w/' + m['title'].replace(' ', '_')
    st['image_path'] = f"assets/images/stages/{st.get('id','')}.jpg" if st.get('id') else ''
    st['image_url'] = man_index.get(('stage', st['title']), {}).get('source_url', '')
    stages.append(st)
wjson('stages.json', stages)

# enemies summary
enemy_map = OrderedDict()
for s in stages:
    for e in s['enemies']:
        nm = e['name']
        if nm not in enemy_map:
            enemy_map[nm] = {'name': nm, 'stages': [], 'max_count': None, 'min_occurs': [], 'levels': set()}
        info = enemy_map[nm]
        info['stages'].append(s['title'])
        try:
            c = int(float(e['count'])) if e['count'] not in ('', None) else None
            if c is not None:
                info['max_count'] = c if info['max_count'] is None else max(info['max_count'], c)
        except Exception:
            pass
        if e.get('min_count'):
            info['min_occurs'].append({'stage': s['title'], 'min': e['min_count']})
        if e.get('level'):
            info['levels'].add(e['level'])
enemies = []
for nm in sorted(enemy_map):
    inf = enemy_map[nm]
    inf['levels'] = sorted(inf['levels'])
    enemies.append(inf)
wjson('enemies.json', enemies)

# ---------------- events ----------------
events = P.parse_events(events_wiki)
# event metadata: special event triggers from main page region routes? infer floor requirements already present
wjson('events.json', events)

# ---------------- symbols ----------------
symbols = E.parse_symbols(record_wiki, deep_wiki)
for cat, rows in symbols.items():
    for r in rows:
        r['image_path'] = f"assets/images/symbols/{r['id']}.png"
        r['image_url'] = man_index.get(('symbol', r['id']), {}).get('source_url', '')
wjson('symbols.json', symbols)

# ---------------- deep exploration ----------------
deep = E.parse_deep_exploration(deep_wiki, col_by_id)
wjson('deep_exploration.json', deep)

# ---------------- monthly mappings ----------------
monthly = E.parse_monthly_mappings(monthly_wiki, record_wiki, col_by_id)
wjson('monthly_mappings.json', monthly)

# ---------------- regions ----------------
regions = E.parse_regions(main_wiki)
wjson('regions.json', regions)

# ---------------- difficulty / squads / ecology ----------------
difficulty = E.parse_difficulty(main_wiki)
# clean enemy_difficulty for 17/18: keep both base and highlighted increment
for d in difficulty:
    if d['name'] in ('波涛迭起·17', '波涛迭起·18'):
        vals = [x.strip() for x in d['enemy_difficulty'].split('\n') if x.strip()]
        d['enemy_difficulty'] = vals[0] if vals else d['enemy_difficulty']
        d['enemy_difficulty_upgrade'] = vals[1] if len(vals) > 1 else ''
wjson('difficulty.json', difficulty)
squads = E.parse_squads(main_wiki)
wjson('squads.json', squads)
ecology = E.parse_ecology(main_wiki)
wjson('ecology_rewards.json', ecology)

# ---------------- endings ----------------
# Extract route blocks in order: end2, end3, end4, hidden region
route_blocks = []
sec_region = main_wiki.split('==区域==')[1].split('\n==生态谱系==')[0]
for m in re.finditer(r"'''进入方式'''", sec_region):
    after = sec_region[m.end():]
    cut = after.find('</div>')
    block = after[:cut if cut > 0 else 2500]
    block = re.split(r'<!--+\s*ED', block)[0]
    block = re.sub(r'<!--.*?-->', '', block, flags=re.S)
    route_blocks.append(P.clean_wiki(block))
# Extract ending-table summary blocks
end_sec = main_wiki.split('\n==结局==')[1].split('\n==本月委托栏==')[0]
sum_blocks = end_sec.split('|style="padding:0"|')[1:]
summaries = {}
for b in sum_blocks:
    eid = int(re.search(r'RO2-END-(\d)', b).group(1))
    title_part = re.search(r'RO2-END-\d/NBT\|(.*?)\]\]', b).group(1)
    tclean = P.sv(title_part)
    lines = [x.strip() for x in tclean.split('\n') if x.strip()]
    en = lines[0] if lines else ''
    cn = lines[1] if len(lines) > 1 else ''
    img = re.search(r'\[\[文件:(Avg pic rogue 2 \d+)\.png', b)
    cond_m = re.search(r'!达成条件\n\|-\n\|(.*?)\n\|', b, re.S)
    cond = P.sv(cond_m.group(1)) if cond_m else ''
    # flavor paragraph after image
    flavor = ''
    fm = re.search(r'\[\[文件:Avg pic rogue 2 \d+\.png[^\]]*\]\]<br>(.*?)\n\|-', b, re.S)
    if fm:
        flavor = P.sv(fm.group(1))
    # subtext lines (探索走向了不同的结局 / 但探索可能回到...)
    subs = []
    for sm in re.finditer(r'<small>(.*?)</small><br>(.*?)\n', b):
        subs.append({'label': P.sv(sm.group(1)), 'text': P.sv(sm.group(2))})
    summaries[eid] = {
        'en': en, 'cn': cn, 'image_file': img.group(1) if img else '',
        'condition': cond, 'flavor': flavor, 'subtexts': subs,
    }

# Ending story parts from 深蓝记录仪 刻时碑林
story_sec = record_wiki.split('==刻时碑林==')[1].split('\n==PRTS额外资料==')[0]
story_parts_by_end = {}
parts_split = re.split(r'\n===Ending (0?\d)：(.*?)===\n', story_sec)
for i in range(1, len(parts_split), 3):
    num = int(parts_split[i]); name = parts_split[i+1].strip(); body = parts_split[i+2]
    parts = []
    for pm in re.finditer(r"\|\s*'''PART (\d+)'''\s*(?:\{\{模糊\|)?\s*(?:<small>(.*?)</small>\s*\}?\}?)?\s*\n\|-\n\|<span[^>]*>(.*?)</span>\n----\n<poem>(.*?)</poem>", body, re.S):
        parts.append({
            'part': int(pm.group(1)),
            'unlock_condition': P.sv(pm.group(2) or ''),
            'title': P.sv(pm.group(3)),
            'text': P.sv(pm.group(4)),
        })
    # fallback: headers without unlocking condition matched
    if not parts:
        for pm in re.finditer(r"'''PART (\d+)'''([^\n]*)\n\|-\n\|<span[^>]*>(.*?)</span>\n----\n<poem>(.*?)</poem>", body, re.S):
            parts.append({'part': int(pm.group(1)), 'unlock_condition': P.sv(pm.group(2)), 'title': P.sv(pm.group(3)), 'text': P.sv(pm.group(4))})
    story_parts_by_end[num] = parts

endings = [
    {
        'id': 1,
        'name': summaries[1]['cn'],
        'name_en': summaries[1]['en'],
        'function': 'PRECIOUS DAILY',
        'boss': 'ISW-DF 认知即重担 / “偏执泡影”',
        'boss_stage': 'ISW-DF 认知即重担',
        'boss_enemy': '“偏执泡影”',
        'condition': summaries[1]['condition'],
        'unlock_steps': [
            '无需前置结局，任意难度均可尝试。',
            '在不持有【深蓝之心】、【决心】、【观望】、【犹疑】的情况下通过第 V 层并完成最终关卡 ISW-DF 认知即重担。',
            '第 V 层险路恶敌固定为【认知即重担】，击败最终 Boss“偏执泡影”后达成结局【平凡即是喜乐】。',
        ],
        'flavor': '出发时预想的目标在终点达成，介于海嗣与人类之间的“偏执泡影”准备在饱餐一顿后迎来明天。日常是命运赐予生灵最大的善意，平凡，即是喜乐。',
        'terminal_stage': 'ISW-DF 认知即重担',
        'key_collectibles': [],
        'prerequisite_endings': [],
        'prts_url': 'https://prts.wiki/w/水月与深蓝之树/深蓝记录仪#刻时碑林',
        'image_file': summaries[1]['image_file'],
        'story_parts': story_parts_by_end.get(1, []),
    },
    {
        'id': 2,
        'name': summaries[2]['cn'],
        'name_en': summaries[2]['en'],
        'function': 'AGE OF THE SILENCE',
        'boss': 'ISW-DF “命运的宠儿” / 最后的骑士',
        'boss_stage': 'ISW-DF “命运的宠儿”',
        'boss_enemy': '最后的骑士',
        'condition': summaries[2]['condition'],
        'unlock_steps': [
            '前置：在【波涛迭起】或以上难度中完成游戏结局【平凡即是喜乐】，解锁本结局的相关事件和收藏品。',
            '第 III 层末尾、【险路恶敌】前可能遭遇事件【狂徒妄念】：以任意方式获得骑士的帮助，获得收藏品【海潮的气息】；此后【猎潮的骑士】会在接下来非隐藏层的战斗中出现在战场上，直至被击败。',
            '（非必须）持有【海潮的气息】时，在抵达第 V 层前可能遭遇事件【骑士仍在】：选择“反抗”消耗 2 目标生命获得【荒诞命运】；或选择“挣脱”获得【骑士骨血】（持有后使【猎潮的骑士】与【最后的骑士】防御力 -80%）；或选择“远离”不获得任何东西。',
            '在抵达第 V 层前保持【猎潮的骑士】存活以维持结局；进入第 V 层后【猎潮的骑士】不再出现，第 V 层险路恶敌变更为【“命运的宠儿”】，最终 Boss 替换为【最后的骑士】。',
            '若【猎潮的骑士】死亡，则该次战斗结算时自动获得【退行的罗辛南特】，【猎潮的骑士】此后不再出现，本次探索永久失去本结局。',
            '以不持有【深蓝之心】【决心】【观望】【犹疑】的状态通过第 V 层并完成 ISW-DF “命运的宠儿”，达成结局【静谧时代】。',
        ],
        'flavor': '无声巨浪拔地而起，骑士的怒吼消失在静谧之中，毁灭伊比利亚的灾难重新降临，而它再也不会褪去。',
        'terminal_stage': 'ISW-DF “命运的宠儿”',
        'key_collectibles': ['海潮的气息', '荒诞命运', '骑士骨血', '退行的罗辛南特'],
        'prerequisite_endings': [1],
        'prts_url': 'https://prts.wiki/w/水月与深蓝之树/深蓝记录仪#刻时碑林',
        'image_file': summaries[2]['image_file'],
        'story_parts': story_parts_by_end.get(2, []),
    },
    {
        'id': 3,
        'name': summaries[3]['cn'],
        'name_en': summaries[3]['en'],
        'function': 'PRICE OF PEACE',
        'boss': 'ISW-DF 大群所向 / 伊莎玛拉，腐化之心',
        'boss_stage': 'ISW-DF 大群所向',
        'boss_enemy': '伊莎玛拉，腐化之心',
        'condition': summaries[3]['condition'],
        'unlock_steps': [
            '前置：在【波涛迭起】或以上难度中完成游戏结局【静谧时代】，解锁本结局的相关事件和收藏品。',
            '第 III 层末尾、【险路恶敌】前可能遭遇事件【开端】：选择“决定潜入深海”，获得收藏品【主教的研究】。持有期间每场战斗过后灯火自动减少（排异反应出现频率增加，且难以通过掷骰获得启示）。',
            '持有【主教的研究】且灯火不少于 20 时，抵达第 V 层末尾【险路恶敌】前可能遭遇事件【深蓝之心】：选择“搜寻园林”，获得诡异收藏品【深蓝之心】（灯火大幅降低，1 名干员立刻产生排异反应，可基于该藏品进入第 VI 层）。',
            '（非必须）持有【深蓝之心】时，第 V 层末尾【险路恶敌】前可能遭遇事件【赞歌】：选择“亲吻猎人们的额头并取走遗物”，获得【绝唱】，通过获得 2 个启示一定程度降低后续战斗难度。',
            '以持有【深蓝之心】的状态通过第 V 层，进入第 VI 层【幽海丛林】；最终 Boss 关变为 ISW-DF 大群所向，最终 Boss 为【伊莎玛拉，腐化之心】，通过第 VI 层即完成结局【息潮的代价】。',
        ],
        'flavor': '“初生”的争端告一段落，为人的祂胜过了非人的祂。静谧褪去，海潮平息，名为水月的生灵再也无法返回大地。',
        'terminal_stage': 'ISW-DF 大群所向',
        'key_collectibles': ['主教的研究', '深蓝之心', '绝唱'],
        'prerequisite_endings': [2],
        'prts_url': 'https://prts.wiki/w/水月与深蓝之树/深蓝记录仪#刻时碑林',
        'image_file': summaries[3]['image_file'],
        'story_parts': story_parts_by_end.get(3, []),
    },
    {
        'id': 4,
        'name': summaries[4]['cn'],
        'name_en': summaries[4]['en'],
        'function': 'STELLA CAERULA',
        'boss': 'ISW-DF 人之光辉 / 伊祖米克，生态泉源',
        'boss_stage': 'ISW-DF 人之光辉',
        'boss_enemy': '伊祖米克，生态泉源',
        'condition': summaries[4]['condition'],
        'unlock_steps': [
            '前置：在【内容拓展·Ⅱ】上线后，于【波涛迭起】或以上难度完成任一可用游戏结局，解锁本结局相关事件与收藏品；另需在【波涛迭起】或以上难度完成结局【静谧时代】以解锁事件【开端】。',
            '第 III 层末尾、【险路恶敌】前可能遭遇事件【开端】：选择“【“深蓝”？！】”，获得【深蓝回忆】（灯火 -100，获得时立即使随机一名干员产生排异反应；持有后前期战斗中遭遇排异反应频率极大幅增加）。',
            '（非必须）持有【深蓝回忆】时，在抵达第 V 层末尾【险路恶敌】前可能遭遇事件【深蓝仪式】：选择“不作任何改动”获得【深蓝之树】（所有敌人攻击速度 +15；完美战斗结算后灯火 +15）；或选择“关闭危险程序”一次性获得 30 灯火。',
            '持有【深蓝回忆】时，在第 IV 层开始至第 V 层末尾【险路恶敌】前可能遭遇事件【升华】：选择出现的任意选项，获得【决心】【观望】【犹疑】之一；灯火不少于 50 时可选择【观望】，灯火不少于 90 时可选择【决心】；三藏品均改变结局，且阻挡数变化会影响后续战斗。',
            '以持有【决心】【观望】【犹疑】其中一件的状态通过第 V 层，进入第 VI 层【幽海丛林】；最终 Boss 关变为 ISW-DF 人之光辉，最终 Boss 为【伊祖米克，生态泉源】，通过第 VI 层即完成结局【如星空般深蓝】。',
        ],
        'flavor': '进化的后裔从泰拉潮水中升起，破开云霄，去往无际星海。此刻，世间再无苦难，只余下新生的喜悦。',
        'terminal_stage': 'ISW-DF 人之光辉',
        'key_collectibles': ['深蓝回忆', '深蓝之树', '决心', '观望', '犹疑'],
        'prerequisite_endings': [2],
        'prts_url': 'https://prts.wiki/w/水月与深蓝之树/深蓝记录仪#刻时碑林',
        'image_file': summaries[4]['image_file'],
        'story_parts': story_parts_by_end.get(4, []),
    },
]
# attach cleaned route text to endings 2-4 for provenance
for idx, eid in enumerate([2, 3, 4]):
    if idx < len(route_blocks):
        endings[eid-1]['prts_route_text'] = route_blocks[idx]
for e in endings:
    e['image_path'] = f"assets/images/endings/ending_{e['id']}.jpg"
    e['image_url'] = man_index.get(('ending', str(e['id'])), {}).get('source_url', '')
wjson('endings.json', endings)

# ---------------- mechanics.json ----------------
def parse_dice_table(t):
    # hardcoded faithful representation from PRTS main page table
    return [
        {'lantern': '100', 'lantern_state': '通明', 'results': {'1-5': '一帆风顺', '6-12': '好运相随'}, 'symbol_cognition': '好运相随 → 获得1个启示'},
        {'lantern': '50~99', 'lantern_state': '摇曳', 'results': {'1-3': '一波三折', '4-12': '一帆风顺'}, 'symbol_cognition': '一帆风顺 → 无事发生'},
        {'lantern': '1~49', 'lantern_state': '暗淡', 'results': {'1-5': '一波三折', '6-12': '一帆风顺'}, 'symbol_cognition': '一波三折 → 1名未受影响的干员产生排异反应'},
        {'lantern': '0', 'lantern_state': '寂灭', 'results': {'1-5': '厄运缠身', '6-12': '一波三折'}, 'symbol_cognition': '厄运缠身 → 2名未受影响的干员产生排异反应'},
    ]

mechanics = {
    'theme': {'cn': '水月与深蓝之树', 'en': 'Mizuki & Caerula Arbor', 'subtitle': 'MIZUKI & CAERULA ARBOR', 'code': 'IS3 / 集成战略 #3', 'release_cn': '2022-09-27 16:00:00', 'end_cn': '2023-06-01 03:59:59', 'unlock': '通关主线关卡 3-8'},
    'initial_values': OrderedDict([('目标生命值','4'),('希望','6'),('源石锭','8'),('可携带干员数','6'),('骰子','1'),('钥匙','0')]),
    'dice_check_table': parse_dice_table(main_wiki),
    'start_buffs': [
        {'name': '更多补给品', 'effect': '获得3护盾值', 'icon': 'shield'},
        {'name': '出发前演讲', 'effect': '获得2希望', 'icon': 'population'},
        {'name': '储备金支援', 'effect': '获得5源石锭', 'icon': 'gold'},
        {'name': '购买收藏品', 'effect': '消耗所有源石锭，获得一件随机收藏品', 'icon': 'relic'},
        {'name': '回收战利品', 'effect': '消耗1希望及等量上限，获得一件随机收藏品', 'icon': 'relic'},
        {'name': '随手拿点啥', 'effect': '获得收藏品热水壶（No.017）', 'icon': 'relic', 'collectible_id': '017'},
        {'name': '多带把钥匙', 'effect': '获得1钥匙', 'icon': 'key'},
        {'name': '求个好兆头', 'effect': '获得2掷骰次数', 'icon': 'dice'},
    ],
    'recruit_combos': [
        {'name': '先手必胜', 'vouchers': ['先锋','狙击','特种'], 'desc': '获得先锋、狙击、特种招募券各一张'},
        {'name': '稳扎稳打', 'vouchers': ['重装','术师','狙击'], 'desc': '获得重装、术师、狙击招募券各一张'},
        {'name': '取长补短', 'vouchers': ['近卫','辅助','医疗'], 'desc': '获得近卫、辅助、医疗招募券各一张'},
        {'name': '随心所欲', 'vouchers': ['随机三张（不会三张同职业）'], 'desc': '随机三张招募券（不会出现三张相同职业），其中必有一张包含4星临时招募的高级招募券；需使用其他招募组合探索一次后解锁。第一张为4星临时招募券，第二张仅可能出现先锋/近卫/重装/特种，第三张仅可能出现狙击/术师/医疗/辅助。'},
    ],
    'updates': [
        {'date': '2025-02-20', 'title': '集成回顾：潮起潮又起', 'details': '追加3个游戏难度（波涛迭起·16~18）；新增1个收藏品（No.262 养育者基因种）；新增“进化、改良基因（组）”“组合排异反应”机制'},
        {'date': '2023-06-01', 'title': '主题完结', 'details': '3:59 主题完结'},
        {'date': '2023-05-01', 'title': '最终更新', 'details': '生态谱系开放至 Lv170；开放追忆映射“童年的终结”（水月）'},
        {'date': '2023-04-15', 'title': '内容拓展Ⅱ：如星空般深蓝', 'details': '追加6个主题关卡（普通5、险路恶敌1）；1个游戏结局；新增2个不期而遇事件、更新1个已有事件；新增24个收藏品；新增9个认知塑造节点'},
        {'date': '2023-04-01', 'title': '月度更新', 'details': '生态谱系开放至 Lv155；追忆映射“碑文倒影”（斯卡蒂）'},
        {'date': '2023-03-01', 'title': '月度更新', 'details': '生态谱系开放至 Lv140；追忆映射“海葬”（歌蕾蒂娅）'},
        {'date': '2023-02-01', 'title': '月度更新', 'details': '生态谱系开放至 Lv125；追忆映射“自虚无中”（归溟幽灵鲨）'},
        {'date': '2023-01-01', 'title': '月度更新', 'details': '生态谱系开放至 Lv110；追忆映射“星辰泡沫”（海沫）'},
        {'date': '2022-12-29', 'title': '内容拓展Ⅰ：深入探索', 'details': '新增游戏模式：深入探索（12个调查条目）'},
        {'date': '2022-12-01', 'title': '月度更新', 'details': '生态谱系开放至 Lv95；追忆映射“守望者”（流明）'},
        {'date': '2022-11-01', 'title': '月度更新', 'details': '生态谱系开放至 Lv80；追忆映射“提灯之人”（艾丽妮）'},
        {'date': '2022-09-27', 'title': '正式上线', 'details': '开放生态谱系至 Lv65；追忆映射“危险注药”（棘刺）；新增54个主题关卡（普通32、险路恶敌12含3个中层Boss关卡及其升级版/3个最终Boss关卡/3个回归Boss关卡、鸭爵与雇员5、特殊挑战5）；3个结局；44个不期而遇事件；237个收藏品'},
    ],
    'notes': [
        '灯火：进入新区域时进行“深入海洋”掷骰检定，灯火值（0~100）决定检定结果区间与符号认知走向；灯火越低越容易出现排异反应。',
        '护盾值：替代临时生命值，优先于目标生命值扣除；可通过护盾/收藏品/行动奖励获得。',
        '钥匙：用于开启漂流秘匣、部分事件选项及深入探索；初始0。',
        '骰子：初始为六面骰，可通过事件/收藏品升级为八面、十二面骰；掷骰次数用于检定与刷新。',
        '符号认知：启示（7种，队伍增益）、排异反应（基础4种/组合6种，单干员减益）、大群的呼唤（8种回响，本层全局效果）。',
        '难度：浪静风平 + 波涛迭起·0~18（进阶式扩展难度，逐级解锁）；仅波涛迭起及以上可解锁收藏品。',
        '内容拓展·Ⅱ起：No.262 养育者基因种与<波涛迭起·16+>的“进化、改良基因（组）”机制；波涛迭起·17+ 以组合排异反应取代基础排异反应。',
    ],
}
wjson('mechanics.json', mechanics)

# ---------------- meta ----------------
meta = {
    'theme_cn': '水月与深蓝之树',
    'theme_en': 'Mizuki & Caerula Arbor',
    'subtitle': 'MIZUKI & CAERULA ARBOR',
    'abbrev': 'IS3 / 集成战略 #3',
    'cn_release': '2022-09-27 16:00:00',
    'cn_end': '2023-06-01 03:59:59',
    'final_update_cn': '2025-02-20（集成回顾：潮起潮又起）',
    'unlock': '通关主线关卡 3-8',
    'prts_url': 'https://prts.wiki/w/水月与深蓝之树',
    'sources': [
        'PRTS Wiki (中文, primary): https://prts.wiki/w/水月与深蓝之树 (action=parse wikitext+text)',
        'PRTS Wiki 子页面: /事件一览, /生物制品陈设, /深蓝记录仪, /深入探索, /追忆映射, /关卡敌人数量速查',
        'PRTS Wiki 关卡一览/活动关卡#水月与深蓝之树 (60 stage pages)',
        'PRTS Wiki API action=query allpages/prefix discovery + imageinfo for image URLs',
    ],
    'source_urls': [
        'https://prts.wiki/w/水月与深蓝之树',
        'https://prts.wiki/w/水月与深蓝之树/事件一览',
        'https://prts.wiki/w/水月与深蓝之树/生物制品陈设',
        'https://prts.wiki/w/水月与深蓝之树/深蓝记录仪',
        'https://prts.wiki/w/水月与深蓝之树/深入探索',
        'https://prts.wiki/w/水月与深蓝之树/追忆映射',
        'https://prts.wiki/w/水月与深蓝之树/关卡敌人数量速查',
        'https://prts.wiki/w/关卡一览/活动关卡',
    ],
    'counts': {
        'events': len(events),
        'event_scenes': sum(len(e['scenes']) for e in events),
        'event_options_all_scenes': sum(len(s['options']) for e in events for s in e['scenes']),
        'collectibles': len(collectibles),
        'stages': len(stages),
        'stage_enemy_entries': sum(len(s['enemies']) for s in stages),
        'unique_enemies': len(enemies),
        'endings': len(endings),
        'regions': len(regions),
        'difficulties': len(difficulty),
        'squads': len(squads),
        'inspirations': len(symbols['inspirations']),
        'rejections_base': len(symbols['rejections_base']),
        'rejections_combo': len(symbols['rejections_combo']),
        'calls': len(symbols['calls']),
        'inspirations_plus': len(symbols['inspirations_plus']),
        'rejections_plus': len(symbols['rejections_plus']),
        'deep_exploration_entries': len(deep),
        'monthly_mappings': len(monthly),
        'ecology_reward_levels': len(ecology),
        'images_in_manifest': len(manifest),
    },
    'image_manifest': 'assets/images/manifest.json',
    'notes': 'Feeds: PRTS Chinese wikitext archived under raw/. Content reflects final state of the theme (including 2025-02-20 集成回顾 update). Text/values should be verified against in-game screens where PRTS marks data as inferred (e.g. prices).',
}
wjson('meta.json', meta)

# ---------------- CSVs ----------------
wcsv('collectibles.csv', collectibles, ['id','name','iconId','rarity','rarity_label','price','group','effect','description','condition','acquisition','notes','badges','image_path','image_url'])
wcsv('stages.csv', [
    {'title': s['title'], 'name': s['name'], 'code': s['code'], 'id': s['id'], 'category': s['category'], 'floor': s['floor'], 'dlc': s['dlc'],
     'difficulty': s['normal'].get('difficulty',''), 'deploy_limit': s['normal'].get('deploy_limit',''), 'initial_cost': s['normal'].get('initial_cost',''),
     'cost_limit': s['normal'].get('cost_limit',''), 'life_points': s['normal'].get('life_points',''), 'enemy_count': s['normal'].get('enemy_count',''),
     'map_size': s['normal'].get('map_size',''), 'min_time': s['normal'].get('min_time',''), 'desc': s['normal'].get('desc',''),
     'intel': s['normal'].get('intel',''), 'has_emergency': bool(s['emergency']), 'emergency_count': len(s['emergency']),
     'enemy_kinds': len(s['enemies']), 'devices': '; '.join(d['name'] for d in s['devices']), 'image_path': s['image_path'], 'image_url': s['image_url'], 'prts_url': s['prts_url']}
    for s in stages])
wcsv('stage_enemies.csv', [
    {'stage': s['title'], 'stage_id': s['id'], 'enemy': e['name'], 'display_name': e['display_name'], 'count': e['count'],
     'min_count': e['min_count'], 'level': e['level'], 'extras': json.dumps(e.get('extra',{}), ensure_ascii=False)}
    for s in stages for e in s['enemies']])
wcsv('stages_emergency.csv', [
    {'stage': s['title'], 'template': em['template'], 'subtype': em['subtype'], 'name': em['name'], 'difficulty': em['difficulty'],
     'desc': em['desc'], 'intel': em['intel'], 'special_terrain': em.get('special_terrain','')}
    for s in stages for em in s['emergency']])
wcsv('events.csv', [
    {'key': e['key'], 'number': e['number'], 'title': e['title'], 'type': e['type'], 'floors': e['floors'], 'description': e['description'],
     'notes': ' | '.join(e['notes']), 'scene_count': len(e['scenes']), 'first_options': len(e['options']), 'all_options': sum(len(s['options']) for s in e['scenes'])}
    for e in events])
wcsv('event_options.csv', [
    {'event_key': e['key'], 'event_title': e['title'], 'scene_index': sc['index'], 'scene_nav': sc['nav'], 'option_index': i+1,
     'mode': o['mode'], 'label': o['label'], 'icon': o['icon'], 'desc': o['desc'], 'extra': o['extra'], 'dest': o['dest'], 'dest_index': o.get('dest_index'),
     'dest_scene': o.get('dest_scene','')}
    for e in events for sc in e['scenes'] for i, o in enumerate(sc['options'])])
wcsv('event_scenes.csv', [
    {'event_key': e['key'], 'event_title': e['title'], 'scene_index': sc['index'], 'nav': sc['nav'], 'name': sc['name'], 'image': sc['image'],
     'floor': sc.get('floor',''), 'etype': sc.get('etype',''), 'notes': ' | '.join(sc.get('notes',[])), 'text': sc['text'], 'options': len(sc['options'])}
    for e in events for sc in e['scenes']])
wcsv('endings.csv', [
    {'id': e['id'], 'name': e['name'], 'name_en': e['name_en'], 'function': e['function'], 'boss': e['boss'], 'boss_stage': e['boss_stage'],
     'boss_enemy': e['boss_enemy'], 'condition': e['condition'], 'prerequisite_endings': ','.join(map(str, e['prerequisite_endings'])),
     'key_collectibles': ','.join(e['key_collectibles']), 'unlock_steps': ' | '.join(e['unlock_steps']), 'flavor': e['flavor'],
     'image_file': e['image_file']}
    for e in endings])
wcsv('enemies.csv', [
    {'name': e['name'], 'stage_count': len(e['stages']), 'stages': ' | '.join(e['stages']), 'max_count': e['max_count'],
     'min_occurs': ' | '.join(f"{x['stage']} (min {x['min']})" for x in e['min_occurs']), 'levels': ','.join(e['levels'])}
    for e in enemies])
wcsv('symbols.csv', [
    {'category': cat, 'id': r['id'], 'name': r['name'], 'image': r['image'], 'effect': r['effect'], 'notes': ' | '.join(r['notes']),
     'flavor': r['flavor'], 'components': ','.join(r.get('components',[]))}
    for cat in ['inspirations','rejections_base','rejections_combo','calls','inspirations_plus','rejections_plus'] for r in symbols[cat]])
wcsv('deep_exploration.csv', [
    {'set': d['set'], 'id': d['id'], 'title': d['title'], 'quote': d['quote'], 'initial_stats': json.dumps(d['initial_stats'], ensure_ascii=False),
     'target': d['target'], 'recruit': d['recruit'], 'initial_collectibles': ', '.join(f"{c['id']} {c['name']}" for c in d['initial_collectibles']),
     'squads': d['squads'], 'special_environment': d['special_environment'], 'rewards': '; '.join(f"{r['name']} x{r['quantity']}" for r in d['rewards'])}
    for d in deep])
wcsv('monthly_mappings.csv', [
    {'title': m['title'], 'operator': m['operator'], 'quote': m['quote'], 'initial_stats': json.dumps(m['initial_stats'], ensure_ascii=False),
     'initial_collectible': (m['initial_collectible']['id'] + ' ' + m['initial_collectible']['name']) if m['initial_collectible'] else '',
     'squads': '; '.join(f"{x['name']}(id{x['id']})" for x in m['squads']), 'vouchers': ','.join(m['vouchers']), 'mission': m['mission'],
     'rewards': '; '.join(f"{r['name']} x{r['quantity']}" for r in m['rewards'])}
    for m in monthly])
wcsv('regions.csv', [
    {'name': r['name'], 'floor': r['floor'], 'description': r['description'], 'node_length': r['node_length'], 'max_branches': r['max_branches'],
     'node_layout': r['node_layout'], 'lose_text': r['lose_text'], 'is_hidden': r['is_hidden'], 'entry_route': r['entry_route'], 'ending_refs': ','.join(r['ending_refs'])}
    for r in regions])
wcsv('difficulty.csv', difficulty)
wcsv('squads.csv', squads)
wcsv('ecology_rewards.csv', ecology)

print('collectibles', len(collectibles), 'stages', len(stages), 'events', len(events), 'endings', len(endings), 'symbols', {k: len(v) for k, v in symbols.items()})
print('deep', len(deep), 'monthly', len(monthly), 'regions', len(regions), 'difficulty', len(difficulty), 'squads', len(squads), 'eco', len(ecology))
