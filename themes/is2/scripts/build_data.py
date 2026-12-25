#!/usr/bin/env python3
"""Build structured IS2 (Phantom & Crimson Solitaire) data from archived PRTS wikitext.

Reads raw/*.wiki, writes data/json/*.json and data/csv/*.csv.
"""
import csv, json, re, sys
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
JSON_DIR = ROOT / "data" / "json"
CSV_DIR = ROOT / "data" / "csv"
JSON_DIR.mkdir(parents=True, exist_ok=True)
CSV_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(ROOT / "scripts"))
from wiki_utils import clean_wiki, sv, strip_comments, find_templates, parse_template_content, split_top, extract_template_field
from parse_templates import parse_events_wikitext

THEME = "傀影与猩红孤钻"
PRTS_BASE = "https://prts.wiki/w/"


def raw_path(title):
    return RAW / (re.sub(r'[\\/:*?"<>|\s]+', "_", title) + ".wiki")


def read_raw(title):
    return raw_path(title).read_text(encoding="utf-8")


def prts_url(title, anchor=None):
    u = PRTS_BASE + title.replace(" ", "_")
    if anchor:
        u += "#" + anchor.replace(" ", "_")
    return u


def write_json(name, obj):
    p = JSON_DIR / name
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", p, "items:", len(obj) if isinstance(obj, list) else "obj")


def write_csv(name, rows, fieldnames=None):
    p = CSV_DIR / name
    if not rows:
        p.write_text("", encoding="utf-8")
        return
    if fieldnames is None:
        fieldnames = []
        for r in rows:
            for k in r:
                if k not in fieldnames:
                    fieldnames.append(k)
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in r.items()})
    print("wrote", p, "rows:", len(rows))


def j(v):
    return json.dumps(v, ensure_ascii=False)


# ----------------------------------------------------------------------------
# Collectibles
# ----------------------------------------------------------------------------
COLLECTIBLE_SECTION_META = {
    "No.001-044 生存助力": ("生存助力", "Survival Aid", 1, 44),
    "No.045-092 斗争之物": ("斗争之物", "Combat Items", 45, 92),
    "No.093-139 专业工具": ("专业工具", "Professional Tools", 93, 139),
    "No.140-176 巧用收藏": ("巧用收藏", "Clever Collection", 140, 176),
    "No.177-192 荣耀之证": ("荣耀之证", "Proof of Glory", 177, 192),
    "No.193-213 叙事珍奇": ("叙事珍奇", "Narrative Curios", 193, 213),
    "PCS? 剧团之密": ("剧团之密", "Troupe Secrets (PCS)", None, None),
    "No.214-238 尘封遗物": ("尘封遗物", "Dust-Laden Relics", 214, 238),
}


def parse_collectibles():
    wt = read_raw(f"{THEME}/长生者宝盒")
    sections = [(m.start(), m.group(1).strip()) for m in re.finditer(r'^==(.*?)==\s*$', wt, re.M)]
    items = []
    for s, e, c in find_templates(wt):
        if not (c.startswith('收藏品') and not c.startswith('收藏品/')):
            continue
        t = parse_template_content(c)
        n = t['named']
        if 'ID' not in n:
            continue
        sec = [name for pos, name in sections if pos < s]
        sec = sec[-1] if sec else ''
        badge_raw = n.get('角标', '')
        badges = re.findall(r'收藏品/角标\|([^}|]+)', badge_raw)
        badge = ','.join(x.strip() for x in badges) if badges else sv(badge_raw)
        item = {
            'id': sv(n.get('ID', '')),
            'name': sv(n.get('名称', '')),
            'iconId': sv(n.get('iconId', '')),
            'rarity': sv(n.get('稀有度', '')),
            'price': sv(n.get('售价', '')),
            'badge': badge,
            'effect': sv(n.get('效果', '')),
            'description': sv(n.get('描述', '')),
            'condition': sv(n.get('条件', '')),
            'acquisition': sv(n.get('获取', '')),
            'purchasable': sv(n.get('可否购买', '')),
            'non_sequential': sv(n.get('nono', '')) == 'true',
            'section': sec,
        }
        meta = COLLECTIBLE_SECTION_META.get(sec)
        if meta:
            item['series_cn'], item['series_en'], lo, hi = meta
        else:
            item['series_cn'], item['series_en'], lo, hi = ('', '', None, None)
        item['rarity_label'] = {'0': 'low', '1': 'mid', '2': 'high'}.get(item['rarity'], item['rarity'])
        item['price_num'] = int(item['price']) if item['price'].isdigit() else None
        item['source_url'] = prts_url(f"{THEME}/长生者宝盒", item['id'])
        items.append(item)
    # stable order: numeric ascending then PCS
    def sort_key(it):
        if it['id'].isdigit():
            return (0, int(it['id']))
        m = re.match(r'PCS(\d+)', it['id'])
        return (1, int(m.group(1)) if m else 999)
    items.sort(key=sort_key)
    return items


# ----------------------------------------------------------------------------
# Events
# ----------------------------------------------------------------------------
def clean_edesc(v):
    v = str(v or '')
    m = re.search(r'\|\s*text\s*=\s*(.*?)\s*\}\}\s*$', v, re.S)
    if m:
        return sv(m.group(1))
    return sv(v)


def parse_events():
    wt = read_raw(f"{THEME}/事件一览")
    raw_events = parse_events_wikitext(wt)
    out = []
    for idx, e in enumerate(raw_events, 1):
        sc0 = e['scenes'][0]
        pos = sc0['pos']
        title = sv(pos[2]) if len(pos) > 2 else e['key']
        desc = sv(pos[3]) if len(pos) > 3 else ''
        image = pos[1] if len(pos) > 1 else ''
        etype = sv(sc0['named'].get('etype', ''))
        floor = sv(sc0['named'].get('floor', ''))
        notes = []
        if sc0['named'].get('edesc'):
            n = clean_edesc(sc0['named']['edesc'])
            if n:
                notes.append(n)
        options = []
        for o in sc0['options']:
            options.append({
                'mode': sv(o['mode']),
                'label': sv(o['label']),
                'icon': sv(o['icon']),
                'result': sv(o['desc']),
                'extra': sv(o['desc2']) if o['desc2'] else '',
                'dest': sv(o['dest']),
                'subChoose': sv(o['subChoose']),
            })
        outcomes = []
        for sc in e['scenes'][1:]:
            sp = sc['pos']
            oopts = []
            for oo in sc['options']:
                oopts.append({
                    'mode': sv(oo['mode']),
                    'label': sv(oo['label']),
                    'icon': sv(oo['icon']),
                    'result': sv(oo['desc']),
                    'extra': sv(oo['desc2']) if oo['desc2'] else '',
                    'dest': sv(oo['dest']),
                })
            outcomes.append({
                'scene': sv(sp[0]) if sp else '',
                'image': sp[1] if len(sp) > 1 else '',
                'title': sv(sp[2]) if len(sp) > 2 else '',
                'text': sv(sp[3]) if len(sp) > 3 else '',
                'options': oopts,
            })
        out.append({
            'id': idx,
            'key': e['key'],
            'title': title,
            'type': etype or '不期而遇',
            'type_explicit': bool(etype),
            'floors': floor,
            'description': desc,
            'image': image,
            'notes': notes,
            'options': options,
            'outcomes': outcomes,
            'source_url': prts_url(f"{THEME}/事件一览", title),
        })
    return out


# ----------------------------------------------------------------------------
# Stages
# ----------------------------------------------------------------------------
def parse_stage_meta():
    wt = read_raw("关卡一览/活动关卡")
    sec = wt[wt.find("==" + THEME + "=="):]
    sec = sec[:sec.find("\n==", 10)]
    BELLS = 'ⅠⅡⅢⅣⅤⅥ'
    pat = re.compile(r'^\|(?:rowspan=\d+(?:\s+width=[^|]*)?\|)?([' + BELLS + r'])')
    cat = ''
    floor = ''
    meta = OrderedDict()
    for ln in sec.splitlines():
        if ln.startswith('!colspan'):
            if 'ISW-NO' in ln:
                cat = '一般作战 / 紧急作战'; floor = ''
            elif 'ISW-DF' in ln:
                cat = '险路恶敌'; floor = ''
            elif 'ISW-DU' in ln:
                cat = '鸭爵表演'; floor = ''
            elif 'ISW-SP' in ln:
                cat = '特殊挑战'; floor = ''
        m = pat.match(ln)
        if m:
            floor = m.group(1)
        for m2 in re.finditer(r'\[\[(ISW-[^|\]]+)\|(.+?)\]\]', ln):
            title = m2.group(1)
            disp = m2.group(2)
            dlc = '内容拓展Ⅱ' if '[Ⅱ]' in disp else ''
            meta[title] = {'category': cat, 'floor': floor, 'dlc': dlc}
    return meta


# event -> battle stage mapping for DU/SP floors (from main page special combat table and events)
SPECIAL_STAGE_EVENTS = {
    'ISW-DU 鸭爵的戏剧': '鸭爵主演？',
    'ISW-DU 鸭爵的宴会': '鸭爵的宴会',
    'ISW-DU 高普尼克之拳': '即兴鸭子演出',
    'ISW-DU 这位乌萨斯人': '有关那位乌萨斯人',
    'ISW-SP “骑士对决”': '幽影狂言',
    'ISW-SP 邪异囚笼': '受缚之血',
    'ISW-SP 无序盛宴': '艺术与疯狂',
    'ISW-SP 自缚': '别打扰他们',
    'ISW-SP 观察': '复仇剧',
}


def parse_quick_counts():
    wt = read_raw(f"{THEME}/关卡敌人数量速查")
    out = {}
    for m in re.finditer(r'\[\[(ISW-[^|\]]+)\|[^\]]+\]\]\s*[：:]\s*([^\n]+)', wt):
        title = m.group(1)
        val = sv(m.group(2).rstrip('|'))
        out[title] = val
    return out


def parse_enemy_template(n):
    nums = set()
    for k in n:
        m = re.match(r'敌人(\d+)(.*)', k)
        if m:
            nums.add(int(m.group(1)))
    enemies = []
    for i in sorted(nums):
        name = sv(n.get(f'敌人{i}', ''))
        if not name:
            continue
        extra = {}
        for k, v in n.items():
            m = re.match(r'敌人' + str(i) + r'(.+)$', k)
            if m and m.group(1) != '':
                extra[m.group(1)] = sv(v)
        enemies.append({
            'name': name,
            'display_name': extra.get('显示名', ''),
            'count': extra.get('数量', ''),
            'min_count': extra.get('数量下限', ''),
            'level': extra.get('级别', ''),
            'stats': {k: v for k, v in extra.items() if k not in ('显示名', '数量', '数量下限', '级别')},
        })
    return enemies


def parse_stage(title, meta, event_floors):
    wt = read_raw(title)
    stage = {
        'title': title,
        'code': '', 'name': '', 'id': '', 'category': meta.get('category', ''),
        'floor': meta.get('floor', ''), 'dlc': meta.get('dlc', ''),
        'difficulty': '', 'deploy_limit': '', 'initial_cost': '', 'cost_limit': '',
        'life_points': '', 'enemy_count': '', 'map_size': '', 'min_time': '',
        'desc': '', 'intel': '', 'special_terrain': '', 'unlock_condition': '', 'recommended_level': '',
        'normal': {}, 'emergency': [], 'enemies': [], 'devices': [], 'summon_sequences': {},
        'battle_event': '', 'battle_event_floors': '', 'quick_enemy_count': '',
        'source_url': prts_url(title),
    }
    for s, e, c in find_templates(wt):
        t = parse_template_content(c)
        nm = t['name'].split('\n')[0].strip()
        n = t['named']
        if nm == '普通关卡信息':
            info = {sv(k): sv(v) for k, v in n.items()}
            stage['normal'] = info
            stage['code'] = info.get('关卡代号', '')
            stage['name'] = info.get('关卡名', '') or title.split(' ', 1)[-1]
            stage['id'] = info.get('关卡id', '')
            stage['difficulty'] = info.get('关卡难度', '')
            stage['deploy_limit'] = info.get('部署上限', '')
            stage['initial_cost'] = info.get('初始COST', '')
            stage['cost_limit'] = info.get('COST上限', '')
            stage['life_points'] = info.get('目标点耐久', '')
            stage['enemy_count'] = info.get('敌人数量', '')
            stage['map_size'] = info.get('地图大小', '')
            stage['min_time'] = info.get('最短用时', '')
            stage['desc'] = info.get('关卡描述', '')
            stage['intel'] = info.get('情报', '')
            stage['special_terrain'] = info.get('特殊地形效果', '')
            stage['unlock_condition'] = info.get('解锁条件', '')
            stage['recommended_level'] = info.get('推荐等级', '')
        elif nm in ('突袭关卡信息', '险路恶敌信息', '追猎关卡信息', '紧急作战信息'):
            info = {sv(k): sv(v) for k, v in n.items()}
            stage['emergency'].append({
                'template': nm,
                'subtype': info.get('子类型', nm),
                'code': info.get('关卡代号', ''),
                'name': info.get('关卡名', ''),
                'difficulty': info.get('关卡难度', ''),
                'desc': info.get('关卡描述', ''),
                'intel': info.get('情报', ''),
                'special_terrain': info.get('特殊地形效果', ''),
                'deploy_limit': info.get('部署上限', ''),
                'initial_cost': info.get('初始COST', ''),
                'cost_limit': info.get('COST上限', ''),
                'life_points': info.get('目标点耐久', ''),
                'enemy_count': info.get('敌人数量', ''),
                'map_size': info.get('地图大小', ''),
                'min_time': info.get('最短用时', ''),
                'fields': info,
            })
        elif nm == '敌方情报':
            stage['enemies'].extend(parse_enemy_template(n))
        elif nm == '关卡装置':
            info = {sv(k): sv(v) for k, v in n.items()}
            stage['devices'].append({
                'name': info.get('装置名称', ''),
                'level': info.get('装置等级', ''),
                'deploy_count': info.get('装置可部署数量', ''),
                'skill': info.get('装置技能', ''),
                'fields': info,
            })
        elif nm == '敌人召唤序列':
            stage['summon_sequences'] = {sv(k): sv(v) for k, v in n.items()}
    # #set: 关卡装置
    m = re.search(r'\{\{#set:\|关卡装置=([^}]*)\}\}', wt)
    if m:
        stage['device_names_from_set'] = sv(m.group(1))
    ev = SPECIAL_STAGE_EVENTS.get(title)
    if ev:
        stage['battle_event'] = ev
        stage['battle_event_floors'] = event_floors.get(ev, '')
        if not stage['floor']:
            stage['floor'] = event_floors.get(ev, '')
    return stage


def parse_all_stages(events):
    meta = parse_stage_meta()
    quick = parse_quick_counts()
    event_floors = {e['title']: e['floors'] for e in events}
    stages = []
    titles = json.loads((RAW / "_stage_titles.json").read_text(encoding="utf-8"))
    for title in titles:
        st = parse_stage(title, meta.get(title, {}), event_floors)
        st['quick_enemy_count'] = quick.get(title, '')
        stages.append(st)
    return stages


# ----------------------------------------------------------------------------
# Endings
# ----------------------------------------------------------------------------
ENDING_DEFS = [
    {
        'id': 1, 'key': 'END1', 'function': 'RO1-END-1', 'name_cn': '舞会终场', 'name_en': 'CRIMSON FINALE',
        'boss': '卢西恩，“猩红血钻”', 'stage': 'ISW-DF 覆水难收', 'stage_name': '覆水难收',
        'condition': '在任意难度且未持有收藏品【恍悟】和【初幕】的情况下，完成关卡 ISW-DF 覆水难收',
        'tagline': '戏剧落幕，演员自舞台上走下，要找的人已经找到，城堡探险已经结束，或许现在是该回到正常生活中的时候了。',
        'terminal_text': '戏剧落幕，演员自舞台上走下，要找的人已经找到，城堡探险已经结束，或许现在是该回到正常生活中的时候了。',
        'image_file': 'Avg 24 RL01.png',
        'unlock_steps': [
            '进入任意难度的常规行动，抵达第Ⅴ层【血月长廊】。',
            '在未持有收藏品【恍悟】和【初幕】的情况下，于第Ⅴ层险路恶敌中完成关卡【ISW-DF 覆水难收】（最终Boss：卢西恩，“猩红血钻”）。',
            '完成关卡后达成结局【舞会终场】。',
        ],
        'key_collectibles': [],
    },
    {
        'id': 2, 'key': 'END2', 'function': 'RO1-END-2', 'name_cn': '滑稽喜剧', 'name_en': 'RIDICULOUS COMEDY',
        'boss': '伤心的大锁', 'stage': 'ISW-DF 别无所求', 'stage_name': '别无所求',
        'condition': '在任意难度且未持有收藏品【恍悟】和【初幕】的情况下，完成关卡 ISW-DF 别无所求',
        'tagline': '探索走向了不同的结局……恍惚之间，你看到了一只巨大的乌萨斯玩偶，它被锁链层层束缚，它正在哭泣。',
        'terminal_text': '戏剧落幕，演员自舞台上走下，要找的人已经找到，城堡探险是否真的就此结束，却无人能够确定。或许，这一切才刚刚开始……',
        'image_file': 'Avg 24 RL02.png',
        'unlock_steps': [
            '在【正式调查】或以上难度中完成游戏结局【舞会终场】，解锁本结局的相关事件和收藏品。',
            '遭遇事件【解脱？】（第Ⅳ层末尾的【古堡馈赠】前可能出现），选择“太可怜了，仔细看看”，消耗1希望，获得收藏品【残破的玩偶】。此后第Ⅴ层的险路恶敌关卡变更为【ISW-DF 别无所求】，最终Boss变为【伤心的大锁】。',
            '（非必须）获得【残破的玩偶】后可能遭遇事件【疯狂玩偶】，连续选择3次“护住玩偶”，损失共计3目标生命后选择“收下”，获得【无用的剪刀】。',
            '（非必须）获得【无用的剪刀】后可能遭遇事件【解脱】，选择“询问对方姓名”，获得【空白遗书】（持有可一定程度降低最终战难度）。',
            '完成关卡【ISW-DF 别无所求】，达成结局【滑稽喜剧】。',
        ],
        'key_collectibles': ['残破的玩偶', '无用的剪刀', '空白遗书'],
    },
    {
        'id': 3, 'key': 'END3', 'function': 'RO1-END-3', 'name_cn': '盛大揭幕', 'name_en': 'GRAND OPENING',
        'boss': '“剧团喉舌”', 'stage': 'ISW-DF 诸事不顺', 'stage_name': '诸事不顺',
        'condition': '在任意难度下完成关卡 ISW-DF 诸事不顺',
        'tagline': '探索走向了不同的结局……如今你已知晓，来自莱塔尼亚的剧团成员正在古堡中操纵着一切。',
        'terminal_text': '报幕人为各位揭开了舞台的帷幕！他同他的演员一起屈身向观众致意，所有的悲喜剧都将上演，开幕归于他，落幕同样。看完这幕戏，向他献花。',
        'image_file': 'Avg 24 RL03.png',
        'unlock_steps': [
            '在【正式调查】或以上难度中完成游戏结局【滑稽喜剧】，解锁本结局的相关事件和收藏品。',
            '遭遇事件【赴宴】（第Ⅲ层末尾的【险路恶敌】前可能出现），选择“白得一套衣服”，获得【替罪领巾】。',
            '通过第Ⅲ层【险路恶敌】：持有【替罪领巾】时，选择多出的收藏品【替补演员】。',
            '持有【替补演员】时，在第Ⅴ层可能遭遇事件【追随者集会】，选择“推门而入”，获得【恍悟】。',
            '在任意难度中以持有收藏品【恍悟】的状态通过第Ⅴ层，即可进入第Ⅵ层【渴欲大厅】，面对最终险路恶敌【ISW-DF 诸事不顺】，最终Boss为【“剧团喉舌”】。',
            '完成关卡【ISW-DF 诸事不顺】，达成结局【盛大揭幕】。',
        ],
        'key_collectibles': ['替罪领巾', '替补演员', '恍悟'],
    },
    {
        'id': 4, 'key': 'END4', 'function': 'RO1-END-4', 'name_cn': '沉默之章', 'name_en': 'SILENT CHAPTER',
        'boss': '“剧作家”', 'stage': 'ISW-DF 再启新篇', 'stage_name': '再启新篇',
        'condition': '在任意难度下完成关卡 ISW-DF 再启新篇',
        'tagline': '探索走向了不同的结局……“你获得了墨水，你也应当书写。与剧作家一起，书写众人的篇章。”',
        'terminal_text': '剧作家笔下皆为真实。流血是真实，眼泪是真实，生死是真实……猩红剧团的真实不仅于此，发现它，寻找它。摆脱它。',
        'image_file': 'Avg 24 RL04.png',
        'unlock_steps': [
            '在本主题【内容拓展Ⅱ】上线后，于【正式调查】或以上难度完成任一可用的游戏结局，解锁本结局的相关事件和收藏品。',
            '通过第Ⅰ层后，在第Ⅲ层末尾的【险路恶敌】前可能遭遇事件【别打扰他们】；选择“靠近听听他们在说什么”，遭遇战斗【ISW-SP 自缚】，战斗胜利后选择获得【死囚之舞】。',
            '获得【死囚之舞】后可能遭遇事件【复仇剧】；选择“看看对方在写什么”，遭遇战斗【ISW-SP 观察】，战斗胜利后选择获得【初幕】。',
            '在任意难度中以持有收藏品【初幕】的状态通过第Ⅴ层，即可进入第Ⅵ层【渴欲大厅】，面对最终险路恶敌【ISW-DF 再启新篇】，最终Boss为【“剧作家”】。',
            '完成关卡【ISW-DF 再启新篇】，达成结局【沉默之章】。',
        ],
        'key_collectibles': ['死囚之舞', '初幕'],
    },
]


def build_endings(collectibles):
    name_to_col = {c['name']: c for c in collectibles}
    out = []
    for d in ENDING_DEFS:
        e = dict(d)
        e['key_collectible_ids'] = [name_to_col[n]['id'] for n in d['key_collectibles'] if n in name_to_col]
        e['prts_url'] = prts_url(THEME, '结局')
        e['stage_url'] = prts_url(d['stage'])
        e['source_urls'] = [prts_url(THEME, '结局'), prts_url(THEME, '区域'), prts_url(d['stage'])]
        out.append(e)
    return out


# ----------------------------------------------------------------------------
# Squads
# ----------------------------------------------------------------------------
def parse_squads():
    wt = read_raw(THEME)
    i = wt.find("'''2. 选择分队'''")
    j = wt.find("当玩家使用某一分队通关后", i)
    seg = wt[i:j]
    rows = re.findall(r'\[\[文件:集成战略 分队 (\d+)\.png\|50px\|link=\]\]<br>([^\n]+)\n\|([^|]+?)\s*\|\|\s*([^\n]+)', seg)
    out = []
    for num, name, effect, unlock in rows:
        out.append({
            'id': int(num), 'name': sv(name), 'effect': sv(effect), 'unlock': sv(unlock).strip("'"),
            'icon_file': f'集成战略 分队 {num}.png',
        })
    return out


# ----------------------------------------------------------------------------
# Plays (活页剧目集)
# ----------------------------------------------------------------------------
def _parse_play_rows(seg, kind):
    out = []
    blocks = seg.split('\n|-')
    idx = 0
    for b in blocks:
        if '集成战略 2 剧目' not in b:
            continue
        m_img = re.search(r'\[\[文件:(集成战略 2 剧目 \d+\.png)', b)
        m_big = re.search(r"<big>(.*?)</big>(.*)", b)
        if not m_big:
            continue
        idx += 1
        icon_file = m_img.group(1) if m_img else ''
        title_raw = m_big.group(1)
        en_raw = m_big.group(2).split('\n', 1)[0]
        name_cn = sv(title_raw)
        name_en = sv(en_raw)
        rest = b[m_big.end():]
        if '----' in rest:
            rest = rest.split('----', 1)[1]
        # description is italic segment ''...'' (not '''...''')
        desc = ''
        mdesc = re.search(r"(?<!')''(?!')(.*?)''(?!')", rest, re.S)
        effect_raw = rest
        notes_raw = ''
        if mdesc:
            effect_raw = rest[:mdesc.start()]
            desc = sv(mdesc.group(1))
            notes_raw = rest[mdesc.end():]
        effect = sv(effect_raw)
        notes = []
        for ln in notes_raw.splitlines():
            ln = ln.strip()
            if ln.startswith('*') or ln.startswith('※'):
                c = sv(ln.lstrip('*※ '))
                if c:
                    notes.append(c)
        out.append({
            'index': idx,
            'kind': kind,  # normal / crimson
            'name_cn': name_cn,
            'name_en': name_en,
            'effect': effect,
            'description': desc,
            'notes': notes,
            'icon_file': icon_file,
            'source_url': prts_url(f"{THEME}/猩红珍藏", '活页剧目集'),
        })
    return out


def parse_plays():
    wt = read_raw(f"{THEME}/猩红珍藏")
    i = wt.find('==活页剧目集==')
    j = wt.find('==PRTS额外资料==', i)
    seg = wt[i:j]
    a = seg.find('===普通剧目===')
    b = seg.find('===猩红剧目===')
    normal = _parse_play_rows(seg[a:b], 'normal')
    crimson = _parse_play_rows(seg[b:], 'crimson')
    return normal + crimson


# ----------------------------------------------------------------------------
# Tactical items
# ----------------------------------------------------------------------------
def parse_tactical_items():
    wt = read_raw(f"{THEME}/猩红珍藏")
    i = wt.find('==战术道具箱==')
    j = wt.find('==活页剧目集==', i)
    seg = wt[i:j]
    out = []
    for m in re.finditer(r'\|rowspan=2 width=64px\| \[\[文件:([^|\]]+)\|[^\]]*\]\]\s*\n\|rowspan=2 width=64px[^|]*\| \[\[文件:([^|\]]+)\|[^\]]*\]\]\s*\n\|[^\n]*\|\s*\'\'\'([^\']+)\'\'\'\s*\n\|-\n\|\s*([^\n]+)', seg):
        item_img, device_img, name, effect = m.groups()
        out.append({
            'id': len(out) + 1,
            'name': sv(name),
            'effect': sv(effect),
            'device': '',
            'icon_file': item_img.strip(),
            'device_icon_file': device_img.strip(),
            'source_url': prts_url(f"{THEME}/猩红珍藏", '战术道具箱'),
        })
        # device name from effect's [[link]]
        links = re.findall(r'\[\[([^|\]]+)(?:\|([^\]]+))?\]\]', m.group(4))
        if links:
            out[-1]['device'] = sv(links[0][1] or links[0][0])
    return out


# ----------------------------------------------------------------------------
# Hallucinations
# ----------------------------------------------------------------------------
def parse_hallucinations():
    wt = read_raw(f"{THEME}/猩红珍藏")
    i = wt.find('=== 幻觉报告册 ===')
    if i < 0:
        i = wt.find('===幻觉报告册===')
    j = wt.find('===探索情报板===', i)
    seg = wt[i:j]
    a = seg.find('====基础幻觉====')
    b = seg.find('====幻觉组合====')
    base_seg = seg[a:b]
    comb_seg = seg[b:]
    base = []
    for b in re.split(r'\n\|-\n?', base_seg):
        m = re.match(r'\s*!style="background:#4B0505; color:white;"\|\s*([^\n]+)\n\|\s*(.*)', b, re.S)
        if not m:
            continue
        name = sv(m.group(1))
        if not name or '新增幻觉' in name:
            continue
        body = m.group(2)
        # separate effect (before italic desc) and notes
        desc = ''
        mdesc = re.search(r"''(?!')(.*?)''", body, re.S)
        first = body.split('<br>', 1)[0]
        effect = sv(first)
        if mdesc:
            desc = sv(mdesc.group(1))
        notes = []
        for ln in re.split(r'<br\s*/?>|\n', body):
            c = sv(ln)
            if c.startswith('*') or c.startswith('※'):
                notes.append(sv(c.lstrip('*※ ')))
        base.append({'name': name, 'effect': effect, 'description': desc, 'notes': notes})
    combos = []
    for b in re.split(r'\n\|-\n?', comb_seg):
        if '&#' in b or '＆' not in b:
            continue
        m = re.search(r'!style="background:#4B0505;[^"]*"\|\s*(.*?)\n!style="background:#290303;[^"]*"\|\s*([^\n]+)\n\|\s*(.*)', b, re.S)
        if not m:
            continue
        comps = [sv(x) for x in re.split(r'<br>|＆', m.group(1)) if sv(x) and sv(x) != '＆']
        name = sv(m.group(2))
        body = m.group(3)
        mdesc = re.search(r"''(?!')(.*?)''", body, re.S)
        desc = sv(mdesc.group(1)) if mdesc else ''
        # main effect: bold text
        meff = re.search(r"'''(.*?)'''", body, re.S)
        effect = sv(meff.group(1)) if meff else ''
        notes = []
        for ln in body.split('<br>'):
            c = sv(ln)
            if c.startswith('*'):
                notes.append(sv(c.lstrip('* ')))
        combos.append({'components': comps, 'name': name, 'effect': effect, 'description': desc, 'notes': notes, 'text': sv(re.sub(r'<br\s*/?>', '\n', body))})
    return {'basic': base, 'fusions': combos}


# ----------------------------------------------------------------------------
# Deep investigation
# ----------------------------------------------------------------------------
def parse_deep_investigation():
    wt = read_raw(f"{THEME}/深入调查")
    # sections
    heads = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(r'^==#(\d+)\s*([^=\n]+?)==\s*$', wt, re.M)]
    out = []
    for k, (s, num, title) in enumerate(heads):
        e = heads[k + 1][0] if k + 1 < len(heads) else len(wt)
        seg = wt[s:e]
        # initial values: four color numbers after 初始状态值
        vals = re.findall(r'\{\{color\|(?:dodgerblue|yellow|mediumspringgreen|white)\|([^}]+)\}\}', seg)
        init = {}
        if len(vals) >= 4:
            init = {'life_points': sv(vals[0]), 'hope': sv(vals[1]), 'originium_ingots': sv(vals[2]), 'squad_size': sv(vals[3])}
        desc_m = re.search(r"''([^']+)''", seg)
        desc = sv(desc_m.group(1)) if desc_m else ''

        def strip_cell(v):
            v = v.strip()
            v = re.sub(r'^(?:[^|\n]*?(?:style|width|colspan|rowspan|align)[^|\n]*\|)+\s*', '', v)
            return v

        def cell_after(label):
            m = re.search(r'\|\s*(?:style="[^"]*"\s*\|)?\s*\'\'\'' + re.escape(label) + r'\'\'\'\s*\n\|\s*(.*?)(?=\n\|-|\n\|\}|\Z)', seg, re.S)
            return strip_cell(m.group(1)) if m else ''

        raw_fields = {}
        for label in ['调查目标', '初始招募与干员', '初始持有收藏品', '可用分队', '特殊环境']:
            raw_fields[label] = cell_after(label)
        operators = re.findall(r'\{\{干员头像\|([^|}]+)', raw_fields['初始招募与干员'])
        no_initial_recruit = '不可进行初始招募' in raw_fields['初始招募与干员']
        squads_raw = sv(re.sub(r'\{\{fa\|[^}]*\}\}', '', raw_fields['可用分队']))
        squads = [x.strip() for x in squads_raw.replace('、', ',').replace('，', ',').split(',') if x.strip()]
        rewards = []
        mrew = re.search(r"调查报酬'''(.*?)\n\|\}", seg, re.S)
        rew_seg = mrew.group(1) if mrew else seg
        for rm in re.finditer(r'\{\{道具图标\|([^}]+)\}\}', rew_seg):
            parts = split_top(rm.group(1), '|')
            nm = sv(parts[0]) if parts else ''
            ct = sv(parts[1]) if len(parts) > 1 and parts[1].strip() else ''
            rewards.append({'name': nm, 'count': ct})
        out.append({
            'id': int(num),
            'title': sv(title),
            'description': desc,
            'initial': init,
            'goal': sv(raw_fields['调查目标']),
            'operators': operators,
            'no_initial_recruit': no_initial_recruit,
            'initial_recruitment': sv(raw_fields['初始招募与干员']),
            'initial_collectibles': sv(raw_fields['初始持有收藏品']),
            'allowed_squads': squads,
            'special_environment': sv(raw_fields['特殊环境']),
            'rewards': rewards,
            'source_url': prts_url(f"{THEME}/深入调查", f"{num} {sv(title)}"),
        })
    return out


# ----------------------------------------------------------------------------
# Monthly squads
# ----------------------------------------------------------------------------
def parse_monthly_squads():
    wt = read_raw(f"{THEME}/月度小队")
    heads = [(m.start(), m.group(1)) for m in re.finditer(r'^==(2022年\d+月[^=\n]*?)==\s*$', wt, re.M)]
    out = []
    for k, (s, title) in enumerate(heads):
        e = heads[k + 1][0] if k + 1 < len(heads) else len(wt)
        seg = wt[s:e]
        mdesc = re.search(r"^''([^']+)''", seg, re.M)
        desc = sv(mdesc.group(1)) if mdesc else ''
        members = []
        mm = re.search(r'\{\{:傀影与猩红孤钻/小队编队\|([^}]+)\}\}', seg)
        if mm:
            members = [sv(x) for x in mm.group(1).split('|') if x.strip()]
        cols = []
        for cs, ce, c in find_templates(seg):
            if c.startswith('收藏品'):
                t = parse_template_content(c)
                if 'ID' in t['named']:
                    cols.append({'id': sv(t['named'].get('ID', '')), 'name': sv(t['named'].get('名称', '')), 'rarity': sv(t['named'].get('稀有度', '')), 'effect': sv(t['named'].get('效果', '')), 'description': sv(t['named'].get('描述', ''))})
        restr = []
        mr = re.search(r'\{\{月度小队分队限制\|([^}]+)\}\}', seg)
        if mr:
            restr = [sv(x) for x in mr.group(1).split(';') if x.strip()]
        mtask = re.search(r"\|\'\'\'任务\'\'\'\s*\n\|([^\n]+)", seg)
        task = sv(mtask.group(1)) if mtask else ''
        mp = re.search(r'\|\'\'\'奖励内容\'\'\'\s*\n\|-\s*\n(\|.*?)(?=\n\|\})', seg, re.S)
        rewards = []
        if mp:
            for rm in re.finditer(r'\{\{道具图标\|([^}]+)\}\}', mp.group(1)):
                parts = split_top(rm.group(1), '|')
                rewards.append({'name': sv(parts[0]) if parts else '', 'count': sv(parts[1]) if len(parts) > 1 else ''})
        out.append({
            'id': k + 1,
            'title': sv(title),
            'month': sv(title).split(' ')[0],
            'description': desc,
            'members': members,
            'initial_collectibles': cols,
            'squad_restrictions': restr,
            'mission': task,
            'rewards': rewards,
            'source_url': prts_url(f"{THEME}/月度小队", sv(title)),
        })
    return out


# ----------------------------------------------------------------------------
# Castle Notes milestones & Backstage upgrades
# ----------------------------------------------------------------------------
def parse_castle_notes():
    wt = read_raw(THEME)
    i = wt.find('==古堡笔记==')
    j = wt.find('==幕后筹备==', i)
    seg = wt[i:j]
    levels = []
    for s0, e0, c in find_templates(seg):
        if not c.startswith('活动里程碑2|'):
            continue
        parts = split_top(c, '|')[1:]
        exp = ''
        pos = []
        for part in parts:
            pp = part.strip()
            if pp.startswith('exp='):
                exp = pp.split('=', 1)[1]
            elif pp.startswith('bg='):
                continue
            else:
                pos.append(pp)
        if len(pos) < 3:
            continue
        level_raw = pos[0]
        special = 'fa|star' in level_raw or '★' in level_raw
        mnum = re.match(r'\s*(\d+)', sv(level_raw))
        lvl = int(mnum.group(1)) if mnum else sv(level_raw)
        reward = sv(pos[1])
        count = sv(pos[2])
        icon_part = pos[3] if len(pos) > 3 else ''
        icon_m = re.search(r'(?:道具图标|家具)\|([^|}]+)', icon_part)
        exp_s = sv(exp)
        levels.append({
            'level': lvl,
            'exp_required': int(exp_s) if exp_s.isdigit() else exp_s,
            'reward': reward,
            'count': count,
            'icon_item': sv(icon_m.group(1)) if icon_m else '',
            'special_reward': special,
        })
    phases = []
    for m in re.finditer(r'<big>\'\'\'(\d{4}/\d{2})\'\'\'</big>.*?LV (\d+) ~ (\d+)', seg):
        phases.append({'phase': m.group(1), 'level_from': int(m.group(2)), 'level_to': int(m.group(3))})
    uniq = OrderedDict()
    for l in levels:
        if l['level'] not in uniq:
            uniq[l['level']] = l
    levels = sorted(uniq.values(), key=lambda x: (x['level'] if isinstance(x['level'], int) else 999))
    return {'levels': levels, 'phases': phases, 'page': prts_url(THEME, '古堡笔记')}


def parse_backstage():
    wt = read_raw(THEME)
    i = wt.find('==幕后筹备==')
    j = wt.find('==猩红珍藏==', i)
    seg = wt[i:j]
    nodes = []
    for s, e, c in find_templates(seg):
        if not c.startswith('集成战略加成节点|'):
            continue
        parts = split_top(c, '|')
        # {{集成战略加成节点|偏好|A|Ⅰ|力量|effect|图标=...|c=10}}
        groups = []
        pos = []
        for p in parts[1:]:
            if re.match(r'^[^={}\[\]]+?=', p) and '==' not in p:
                k, v = p.split('=', 1)
                groups.append((k.strip(), v))
            else:
                pos.append(p.strip())
        # sometimes named args come after positional; parse template via parse_template_content
        t = parse_template_content(c)
        p = t['pos']
        n = t['named']
        if len(p) >= 5:
            nodes.append({
                'type': sv(p[0]), 'group': sv(p[1]), 'tier': sv(p[2]), 'name': sv(p[3]), 'effect': sv(p[4]),
                'icon': sv(n.get('图标', '')), 'cost': sv(n.get('c', '')),
            })
    # section context (tabber range) not retained; keep flat
    return {'nodes': nodes, 'page': prts_url(THEME, '幕后筹备')}


# ----------------------------------------------------------------------------
# Illustrations / gallery in 猩红珍藏
# ----------------------------------------------------------------------------
def parse_illustrations():
    wt = read_raw(f"{THEME}/猩红珍藏")
    i = wt.find('==过往演出展览==')
    j = wt.find('==通讯记录仪==', i)
    seg = wt[i:j]
    lines = seg.splitlines()
    out = []
    k = 0
    while k < len(lines):
        ln = lines[k]
        m = re.search(r'\[\[文件:([^|\]]+)\|128px\]\]', ln)
        if not m:
            k += 1
            continue
        fname = m.group(1).strip()
        title_line = ''
        k2 = k + 1
        if k2 < len(lines) and lines[k2].startswith('|'):
            title_line = lines[k2]
            k2 += 1
        # skip to desc line after |-
        desc_line = ''
        while k2 < len(lines) and k2 < k + 8:
            if lines[k2].startswith('|-'):
                if k2 + 1 < len(lines) and lines[k2 + 1].startswith('|'):
                    desc_line = lines[k2 + 1]
                k2 += 2
                break
            k2 += 1
        # clean title line: drop style attr, fa templates and file links
        mb = re.search(r"'''(.*?)'''", title_line)
        tclean = re.sub(r'\{\{fa\|[^}]*\}\}', '', title_line)
        tclean = re.sub(r'\[\[[^\]]*\]\]', '', tclean)
        parts = tclean.split('|')
        title_raw = mb.group(1) if mb else (parts[-1] if len(parts) > 1 else tclean)
        is_main = 'fa|tv' in title_line
        desc_clean = re.sub(r'^\s*\|\s*', '', desc_line)
        out.append({
            'id': len(out) + 1,
            'title': sv(title_raw),
            'description': sv(desc_clean),
            'image_file': fname,
            'is_main_illustration': is_main,
            'source_url': prts_url(f"{THEME}/猩红珍藏", '过往演出展览'),
        })
        k = k2 if k2 > k else k + 1
    return out


# ----------------------------------------------------------------------------
# Difficulties
# ----------------------------------------------------------------------------
def parse_difficulties():
    wt = read_raw(THEME)
    i = wt.find('==开始探索==')
    j = wt.find('==区域==', i)
    seg = wt[i:j]
    out = []

    def parse_block(block, mode):
        rows = []
        lines = block.splitlines()
        k = 0
        while k < len(lines):
            ln = lines[k]
            if ln.startswith('|') and "'''" in ln and 'colspan' not in ln and ('正式调查' in ln or '古堡观光' in ln):
                mname = re.search(r"'''(.*?)'''", ln)
                if mname:
                    name = sv(mname.group(1))
                    vals = []
                    kk = k + 1
                    while kk < len(lines) and len(vals) < 3:
                        l2 = lines[kk]
                        if l2.startswith('|') and not l2.startswith('|-') and not l2.startswith('|}'):
                            cell = l2[1:].strip()
                            cell = re.sub(r'^(?:[^|\n]*?(?:style|colspan|width)[^|\n]*\|)+\s*', '', cell)
                            vals.append(cell)
                        kk += 1
                    if len(vals) == 3:
                        rows.append({
                            'name': name,
                            'mode': mode,
                            'level': sv(vals[0]),
                            'modifier': sv(vals[1]),
                            'score_multiplier': sv(vals[2]),
                        })
                        k = kk
                        continue
            k += 1
        return rows

    def parse_legacy(block):
        rows = []
        for ln in block.splitlines():
            if "'''" in ln and ('古堡观光' in ln or '正式调查' in ln or '直面灾厄' in ln) and 'style=' in ln:
                mname = re.search(r"'''(.*?)'''", ln)
                if not mname:
                    continue
                rows.append(sv(mname.group(1)))
        return rows

    a = seg.find('进阶式（回顾后）')
    b = seg.find('三难度（回顾前）')
    if a >= 0:
        out += parse_block(seg[a:b if b > a else len(seg)], 'progression')
    out += [
        {'name': '古堡观光', 'mode': 'legacy', 'level': 'N/A', 'modifier': '“静音小队”全程保驾护航', 'score_multiplier': '×0.5'},
        {'name': '正式调查', 'mode': 'legacy', 'level': 'N/A', 'modifier': '无初始收藏品', 'score_multiplier': '×1.0'},
        {'name': '直面灾厄', 'mode': 'legacy', 'level': 'N/A', 'modifier': '随机一个负面效果收藏品和一个正面效果收藏品', 'score_multiplier': '×1.2'},
    ]
    uniq = OrderedDict()
    for d in out:
        uniq[(d['mode'], d['name'])] = d
    return list(uniq.values())



# ----------------------------------------------------------------------------
# Regions, node types, investment system
# ----------------------------------------------------------------------------
REGIONS = [
    {'floor': 'Ⅰ', 'name': '迷雾歧途', 'name_en': '', 'time': '17:03',
     'description': '雾气蔓延，小队迷失了方向，我们究竟是在向前进，还是在自我溶解？',
     'base_length': 4, 'max_branches': 3,
     'layout': '【1个战斗节点】→【2~3个不期而遇/幕间余兴】→【？个？？？？】→【诡意行商】',
     'fail_text': '浓雾将你彻底浸没，你再也不需要寻找出路了，这里就是你的家。',
     'endings': []},
    {'floor': 'Ⅱ', 'name': '落阳庭院', 'name_en': '', 'time': '19:24',
     'description': '落日余晖铺满庭院，但那并不是希望的色彩。请进吧，请进吧，迷路的客人，古堡欢迎你们。',
     'base_length': 4, 'max_branches': 3,
     'layout': '【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个古堡馈赠】',
     'fail_text': '古堡为客人留下了考验，而你没能承受住失败的代价。',
     'endings': []},
    {'floor': 'Ⅲ', 'name': '故土残躯', 'name_en': '', 'time': '20:36',
     'description': '当雾气漫入古堡，藤蔓攀上廊柱，黑夜似乎暂且退往了他处。然而在享受此刻的安宁时，也还请铭记，黑暗如影随形。',
     'base_length': 6, 'max_branches': 3,
     'layout': '【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【险路恶敌】',
     'fail_text': '你倒在暗影中，成为了历史尘埃的一部分。',
     'endings': []},
    {'floor': 'Ⅳ', 'name': '噩梦之始', 'name_en': '', 'time': '21:53',
     'description': '夜幕降下，无人古堡的蜡烛却兀自亮起，无声梦魇在阴影间徘徊，捕猎迷途的猎物。',
     'base_length': 6, 'max_branches': 3,
     'layout': '【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个古堡馈赠】',
     'fail_text': '蜡烛依旧在闪烁，你也仍在古堡中，但陷于无尽噩梦后，你再也无法醒来。',
     'endings': []},
    {'floor': 'Ⅴ', 'name': '血月长廊', 'name_en': '', 'time': '00:00',
     'description': '血月之夜在许多记载中都是不幸的开端，而这份厄运，现在正透过窗户，打在我们身上。',
     'base_length': 7, 'max_branches': 3,
     'layout': '【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【？个？？？？】→【险路恶敌】',
     'fail_text': '血月之下会出现什么？惊骇？恐惧？哀嚎？好吧，这些好像都在你身上发生过了。',
     'endings': ['舞会终场', '滑稽喜剧']},
    {'floor': 'Ⅵ', 'name': '渴欲大厅', 'name_en': '', 'time': '--:--',
     'description': '纯粹且真实的欲望凌驾于时序之上，将这块空间彻底收入囊中。在这里，只有对美、对艺术、对完满的无尽渴盼。',
     'base_length': 4, 'max_branches': 1,
     'layout': '【诡意行商】→【安全的角落】→【1个战斗节点】→【险路恶敌】',
     'fail_text': '很可惜，你还有缺憾。',
     'endings': ['盛大揭幕', '沉默之章']},
]

NODE_TYPES = [
    {'name_cn': '作战', 'name_en': 'COMBAT OPS.', 'code': 'COMBAT', 'description': '遭遇一场随机战斗，不同区域的敌人作战方式会有所不同。战胜敌人可以获取随机奖励。'},
    {'name_cn': '紧急作战', 'name_en': 'EMERGENCY OPS.', 'code': 'EMERGENCY', 'description': '遭遇一场难度更高的战斗，相比于普通作战，敌人的强度会显著提升，战胜敌人可以获取的奖励也更多。'},
    {'name_cn': '险路恶敌', 'name_en': 'DREADFUL FOE', 'code': 'DREADFUL', 'description': '遭遇一场有领袖级别敌人出没的极难战斗。某些特殊领袖只会在达成特定条件时出现；领袖级别敌人进入目标点会扣除较多的目标生命值。'},
    {'name_cn': '不期而遇', 'name_en': 'ENCOUNTER', 'code': 'ENCOUNTER', 'description': '遭遇一次随机事件。不同区域的事件内容会有所不同。某些特殊事件只会在达成特定条件时出现。'},
    {'name_cn': '古堡馈赠', 'name_en': 'WISH', 'code': 'WISH', 'description': '随机获得一个已解锁的非限定收藏品。进入后概率变化为“命运馈赠”，从而有机会获得一个已解锁的高稀有度非限定收藏品。'},
    {'name_cn': '安全的角落', 'name_en': 'SAFE HOUSE', 'code': 'SAFEHOUSE', 'description': '可以临时休息片刻的节点。在此获取可选的随机三个增益中的一个。'},
    {'name_cn': '幕间余兴', 'name_en': 'DOWNTIME RECREATION', 'code': 'DOWNTIME', 'description': '遭遇一次随机娱乐事件。交换不同种类的资源，或者消耗资源换取随机奖励。'},
    {'name_cn': '诡意行商', 'name_en': 'ROGUE TRADER', 'code': 'TRADER', 'description': '可以消耗源石锭购买道具（包括招募券和战术道具）和收藏品的商店。第一层<迷雾歧途>的商店必定出售1个支援道具，且仅会出现先锋/术师/医疗三种职业的招募券。'},
]

INVESTMENT = {
    'name': '前瞻性投资系统',
    'description': '在探索中行进到【诡意行商】节点时概率解锁坎诺特的前瞻性投资系统；首次出现后本次探索之后的所有【诡意行商】节点都能访问。仅在【常规行动】模式中生效。',
    'thresholds': [
        {'amount': 25, 'reward': '诡意行商中会额外出售一个商品'},
        {'amount': 100, 'reward': '解锁收藏品【无瑕宝玉】(ID 013)'},
        {'amount': 200, 'reward': '“前瞻性投资系统”中开放“余额提取”功能'},
        {'amount': 325, 'reward': '解锁收藏品【金酒之杯】(ID 167)'},
        {'amount': 500, 'reward': '诡意行商中会额外出售一个商品'},
    ],
    'max_balance': 999,
    'withdrawal': '历史最高投资额度达到200后解锁。每次消耗2^(n-1)余额提取1源石锭，n为在当前商店节点进行提款的次数，提款6次及以上时达到最大值（每次消耗32余额）。下一次造访【诡意行商】时重新计算提取次数。',
    'source_url': prts_url(THEME, '独特机制'),
}


def main():
    collectibles = parse_collectibles()
    events = parse_events()
    stages = parse_all_stages(events)
    endings = build_endings(collectibles)
    squads = parse_squads()
    plays = parse_plays()
    tactical = parse_tactical_items()
    hallucinations = parse_hallucinations()
    deep = parse_deep_investigation()
    monthly = parse_monthly_squads()
    castle = parse_castle_notes()
    backstage = parse_backstage()
    illustrations = parse_illustrations()
    difficulties = parse_difficulties()

    write_json("collectibles.json", collectibles)
    write_json("events.json", events)
    write_json("stages.json", stages)
    write_json("endings.json", endings)
    write_json("squads.json", squads)
    write_json("plays.json", plays)
    write_json("tactical_items.json", tactical)
    write_json("hallucinations.json", hallucinations)
    write_json("deep_investigation.json", deep)
    write_json("monthly_squads.json", monthly)
    write_json("castle_notes.json", castle)
    write_json("backstage.json", backstage)
    write_json("illustrations.json", illustrations)
    write_json("difficulties.json", difficulties)
    write_json("regions.json", REGIONS)
    write_json("node_types.json", NODE_TYPES)
    write_json("investment.json", INVESTMENT)

    meta = {
        'theme': '傀影与猩红孤钻',
        'theme_en': 'Phantom & Crimson Solitaire',
        'theme_full_cn': '集成战略「傀影与猩红孤钻」',
        'subtitle': 'PHANTOM & CRIMSON SOLITAIRE',
        'theme_id': 'ro1 / IS2',
        'release_cn': '2022-01-05 16:00:00',
        'end_cn': '2022-09-01 03:59:59',
        'status': '已完结 (完结; 2025-06-05 集成回顾：重返古堡 added 15-level progression, 10 collectibles, 4 base hallucinations, 猩红剧目 & 幻觉融合)',
        'counts': {
            'events': len(events),
            'collectibles': len(collectibles),
            'collectibles_numbered': sum(1 for c in collectibles if c['id'].isdigit()),
            'collectibles_pcs': sum(1 for c in collectibles if c['id'].startswith('PCS')),
            'stages': len(stages),
            'stages_by_category': dict(Counter(s['category'] for s in stages)),
            'stages_by_code': dict(Counter(s['code'] for s in stages)),
            'stages_with_emergency': sum(1 for s in stages if s['emergency']),
            'endings': len(endings),
            'squads': len(squads),
            'plays': len(plays),
            'plays_normal': sum(1 for p in plays if p['kind'] == 'normal'),
            'plays_crimson': sum(1 for p in plays if p['kind'] == 'crimson'),
            'tactical_items': len(tactical),
            'hallucinations_basic': len(hallucinations['basic']),
            'hallucinations_fusions': len(hallucinations['fusions']),
            'deep_investigation': len(deep),
            'monthly_squads': len(monthly),
            'castle_note_levels': len(castle['levels']),
            'backstage_nodes': len(backstage['nodes']),
            'illustrations': len(illustrations),
            'regions': len(REGIONS),
            'node_types': len(NODE_TYPES),
            'enemies_indexed': sum(len(s['enemies']) for s in stages),
        },
        'source_urls': {
            'main': prts_url(THEME),
            'events': prts_url(f"{THEME}/事件一览"),
            'collectibles': prts_url(f"{THEME}/长生者宝盒"),
            'crimson_collection': prts_url(f"{THEME}/猩红珍藏"),
            'squads': prts_url(f"{THEME}/小队编队"),
            'monthly_squads': prts_url(f"{THEME}/月度小队"),
            'deep_investigation': prts_url(f"{THEME}/深入调查"),
            'merchant': prts_url(f"{THEME}/诡意行商"),
            'quick_counts': prts_url(f"{THEME}/关卡敌人数量速查"),
            'stage_list': prts_url("关卡一览/活动关卡") + "#傀影与猩红孤钻",
        },
        'notes': [
            'Primary source: PRTS Wiki Chinese, action=parse wikitext + rendered text, archived 2026-12-25/26.',
            '45 events = 36 launch + 2 content-expansion events + 4 special/extra events (41-43,45) + 3 special-node variants (39-40,44).',
            '54 stages = 36 ISW-NO (normal/emergency pairs) + 9 ISW-DF + 4 ISW-DU + 5 ISW-SP.',
            '245 collectibles = 238 sequential numbered + 7 PCS (剧团之密) non-sequential special collectibles.',
        ],
        'fetched_at': '2026-12-26',
    }
    write_json("meta.json", meta)
    print(json.dumps(meta['counts'], ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
