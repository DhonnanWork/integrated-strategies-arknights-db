import re, json, os, glob
from parse_templates import *

WRAPPER_TEMPLATES = ('color','colour','colored','TextColor','弹窗','黑幕','模糊','blur')

def clean_wiki(s):
    if s is None:
        return ''
    s = str(s)
    s = s.replace('<br>', '\n').replace('<br/>', '\n').replace('<br />', '\n')
    s = re.sub(r'\{\{#widget:[^{}]*\}\}', '', s)
    # unwrap display templates (repeat for nesting)
    for _ in range(10):
        old = s
        # {{color|#xxx|text}} and {{color|text}} variants -> last positional
        s = re.sub(r'\{\{(?:color|colour|colored|TextColor|弹窗|黑幕|模糊|blur)\|[^{}]*?\|([^{}]*)\}\}', r'\1', s)
        s = re.sub(r'\{\{(?:ruby|注音)\|([^{}|]*)\|[^{}]*\}\}', r'\1', s)
        s = re.sub(r'\{\{(?:mdi|fa|图标|icon)[^{}]*\}\}', '', s)
        s = re.sub(r'\{\{popup/range\|[^{}]*\}\}', '', s)
        s = re.sub(r'\{\{数量\|[^{}]*?\|([^{}]*)\}\}', r'\1', s)
        # generic single-arg template -> keep arg? Dangerous; only known display wrappers
        s = re.sub(r'\{\{(?:模糊|黑幕|强调|small|big|serif)\|([^{}]*)\}\}', r'\1', s)
        if s == old:
            break
    # remaining templates: remove
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:File|文件|Image):[^\]]*\]\]', '', s)
    s = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\[\[([^\]]*)\]\]', r'\1', s)
    s = s.replace("'''", '').replace("''", '')
    s = re.sub(r'</?(?:span|div|p|sup|sub|b|i|u|small|big|center|font|ref|references|nowiki|br|hr|ruby|rt|rp|table|tr|td|th|tbody|thead|ul|ol|li|a|img|style|strong|em|code|poem|blockquote)(?:\s[^>]*)?/?>', '', s, flags=re.I)
    s = re.sub(r'\n{2,}', '\n', s)
    s = re.sub(r'[ \t]+', ' ', s)
    return s.strip()


def sv(v):
    """strip scalar value"""
    return clean_wiki(v).strip()


def parse_collectibles(text):
    items = []
    for s, e, c in find_templates(text):
        if not (c.startswith('收藏品|') or c.startswith('收藏品\n')):
            continue
        t = parse_template_content(c)
        if 'ID' not in t['named'] or '名称' not in t['named']:
            continue
        n = t['named']
        items.append({
            'id': sv(n.get('ID', '')),
            'name': sv(n.get('名称', '')),
            'iconId': sv(n.get('iconId', '')),
            'rarity': sv(n.get('稀有度', '')),
            'price': sv(n.get('售价', '')),
            'effect': sv(n.get('效果', '')),
            'description': sv(n.get('描述', '')),
            'badge': sv(n.get('角标', '')),
            'condition': sv(n.get('条件', '')),
            'acquisition': sv(n.get('获取', '')),
            'raw': c,
        })
    return items


def parse_parts(text):
    items = []
    for s, e, c in find_templates(text):
        if not c.startswith(':沉沦者的黑流树海/零件'):
            continue
        t = parse_template_content(c)
        n = t['named']
        if '名称' not in n:
            continue
        items.append({
            'name': sv(n.get('名称', '')),
            'id': sv(n.get('ID', '')),
            'type': sv(n.get('类型', '')),
            'rarity': sv(n.get('稀有度', '')),
            'price_mode': sv(n.get('价格模式', '')),
            'price': sv(n.get('售价', '') or n.get('购买价', '')),
            'sell_price': sv(n.get('出售价', '')),
            'effect': sv(n.get('效果', '')),
            'description': sv(n.get('描述', '')),
            'condition': sv(n.get('条件', '')),
            'acquisition': sv(n.get('获取', '')),
            'raw': c,
        })
    return items


def parse_events(text):
    raw_events = parse_events_wikitext(text)
    out = []
    for e in raw_events:
        sc0 = e['scenes'][0]
        pos = sc0['pos']
        title = sv(pos[2]) if len(pos) > 2 else e['key']
        desc = sv(pos[3]) if len(pos) > 3 else ''
        notes = []
        if 'edesc' in sc0['named']:
            notes.append(sv(sc0['named']['edesc']))
        options = []
        for o in sc0['options']:
            options.append({
                'label': sv(o['label']),
                'result': sv(o['desc']),
                'extra': sv(o['desc2']) if o['desc2'] else '',
                'dest': sv(o['dest']),
                'mode': sv(o['mode']),
                'icon': sv(o['icon']),
            })
        outcomes = []
        for sc in e['scenes'][1:]:
            sp = sc['pos']
            od = sv(sp[3]) if len(sp) > 3 else ''
            oopts = []
            for oo in sc['options']:
                oopts.append({'label': sv(oo['label']), 'result': sv(oo['desc']), 'dest': sv(oo['dest'])})
            outcomes.append({'scene': sv(sp[0]) if sp else '', 'text': od, 'options': oopts})
        etype = sv(sc0['named'].get('etype', ''))
        floor = sv(sc0['named'].get('floor', ''))
        if not floor:
            m = re.search(r'floor=([^|}\n]+)', sc0['raw'])
            if m:
                floor = m.group(1)
        # infer event node type: keys res/relic/normal/bat/hire/task/bomb/chimera/end5/revive = regular 不期而遇
        if not etype:
            if e['key'].startswith('事件evacuate'):
                etype = '险路小径'
            elif e['key'] == '事件final1':
                etype = '险路尽头'
            else:
                etype = '不期而遇'
        out.append({
            'key': e['key'], 'title': title, 'type': etype, 'floors': floor,
            'description': desc, 'notes': [n for n in notes if n], 'options': options,
            'outcomes': outcomes, 'raw': e['scenes'][0]['raw'],
        })
    return out


def parse_stage(text):
    temps = []
    for s, e, c in find_templates(text):
        temps.append(parse_template_content(c))
    stage = {'name': '', 'code': '', 'id': '', 'desc': '', 'normal': {}, 'emergency': [], 'enemies': [], 'devices': []}
    for t in temps:
        if t['name'] == '普通关卡信息':
            n = t['named']
            info = {
                'code': sv(n.get('关卡代号', '')), 'name': sv(n.get('关卡名', '')),
                'id': sv(n.get('关卡id', '')), 'difficulty': sv(n.get('关卡难度', '')),
                'deploy_limit': sv(n.get('部署上限', '')), 'initial_cost': sv(n.get('初始COST', '')),
                'cost_limit': sv(n.get('COST上限', '')), 'life_points': sv(n.get('目标点耐久', '')),
                'enemy_count': sv(n.get('敌人数量', '')), 'map_size': sv(n.get('地图大小', '')),
                'min_time': sv(n.get('最短用时', '')), 'desc': sv(n.get('关卡描述', '')),
            }
            stage['normal'] = info
            stage['name'] = info['name']
            stage['code'] = info['code']
            stage['id'] = info['id']
            stage['desc'] = info['desc']
        elif t['name'] in ('突袭关卡信息', '险路恶敌信息', '追猎关卡信息'):
            n = t['named']
            stage['emergency'].append({
                'template': t['name'], 'subtype': sv(n.get('子类型', t['name'])),
                'name': sv(n.get('关卡名', '')), 'difficulty': sv(n.get('关卡难度', '')),
                'desc': sv(n.get('关卡描述', '')), 'intel': sv(n.get('情报', '')),
                'raw': n,
            })
        elif t['name'] == '敌方情报':
            n = t['named']
            nums = set()
            for k in n:
                m = re.match(r'敌人(\d+)(.*)', k)
                if m:
                    nums.add(int(m.group(1)))
            for i in sorted(nums):
                name = sv(n.get(f'敌人{i}', ''))
                if not name:
                    continue
                stage['enemies'].append({
                    'name': name,
                    'display_name': sv(n.get(f'敌人{i}显示名', '')),
                    'count': sv(n.get(f'敌人{i}数量', '')),
                    'min_count': sv(n.get(f'敌人{i}数量下限', '')),
                    'level': sv(n.get(f'敌人{i}级别', '')),
                    'raw': {k: sv(v) for k, v in n.items() if k.startswith(f'敌人{i}')},
                })
        elif t['name'] == '关卡装置':
            n = t['named']
            stage['devices'].append({'name': sv(n.get('装置名称', '')), 'level': sv(n.get('装置等级', '')),
                                     'skill': sv(n.get('装置技能', ''))})
    return stage


def stage_meta_from_list(text):
    """Map stage title -> {category, floor, dlc} from 关卡一览/活动关卡 section."""
    sec = text.split('==沉沦者的黑流树海==')[1].split('\n==', 1)[0]
    meta = {}
    category = ''
    floor = ''
    for line in sec.splitlines():
        low = line
        # category headers (reset floor in each new sub-table)
        newcat = ''
        if '一般作战' in low:
            newcat = '一般作战/紧急作战'
        elif '险路恶敌' in low:
            newcat = '险路恶敌'
        elif '鸭爵与雇员' in low:
            newcat = '鸭爵与雇员'
        elif '狭路相逢' in low and ('!' in low or 'colspan' in low):
            newcat = '狭路相逢'
        elif '特殊挑战' in low:
            newcat = '特殊挑战'
        elif '居民' in low and ('colspan' in low and ('!' in low or '|' in low)):
            newcat = '流窜居民/居民据点'
        elif '坎诺特的挑战' in low:
            newcat = '坎诺特的挑战'
        elif '追猎' in low:
            newcat = '追猎'
        if newcat:
            category = newcat
            floor = ''
        m = re.search(r'\|\s*(?:rowspan=\d+\s+)?colspan=2[^|]*\|\s*([ⅠⅡⅢⅣⅤ0i]+)\s*$', line.strip())
        if m:
            floor = m.group(1)
        if 'ISW-' in line and '[[' in line:
            dlc = '[I]' if '<sup>[I]</sup>' in line else ''
            for m2 in re.finditer(r'\[\[(ISW-[^|\]]+)\|', line):
                meta[m2.group(1)] = {'category': category, 'floor': floor, 'dlc': dlc}
    return meta
