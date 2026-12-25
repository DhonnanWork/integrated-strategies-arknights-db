#!/usr/bin/env python3
"""Parsers for Arknights IS3 (水月与深蓝之树 / Mizuki & Caerula Arbor) data from PRTS wikitext."""
import re, json
from pathlib import Path
from parse_templates import find_templates, parse_template_content, split_top

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"

# ---------------- cleaner (adapted from IS7 _tools/parse_all.py) ----------------
def _unwrap_template(content):
    parts = split_top(content, '|')
    name = parts[0].strip()
    pos = parts[1:]
    if name in ('color', 'colour', 'colored', 'TextColor', 'font', 'Font', '模糊', '黑幕', '强调', 'small', 'big', 'serif', '数量', 'bigger', 'large', '文字'):
        cand = [p for p in pos if not re.match(r'^\s*[A-Za-z_][A-Za-z0-9_]*\s*=', p)]
        if not cand:
            cand = [p for p in pos if p.strip()]
        for p in reversed(cand):
            if p.strip():
                return p
        return ''
    if name in ('ruby', '注音', '变动数值', '术语', '修正'):
        return pos[0] if pos else ''
    if name in ('colorlink', '彩色链接'):
        return pos[-1] if pos else ''
    if name in ('mdi', 'fa', '图标', 'icon', 'popup', 'popup/range', 'popup/内容', '收藏品/角标', '收藏品/快捷图标', '道具图标', '#vardefine', '#widget', '#lsth', '#var', '#invoke', 'CSS_image_crop', '皮肤头像', '名片头像', '招聘合同', '家具', '敌人头像', 'PassageSwitch', '显示弹出'):
        return ''
    return ''

def clean_wiki(s):
    if s is None:
        return ''
    s = str(s)
    s = s.replace('<br>', '\n').replace('<br/>', '\n').replace('<br />', '\n')
    s = s.replace('{{=}}', '=').replace('{{!}}', '|')
    s = re.sub(r'\{\{(?:#)?widget:[^{}]*\}\}', '', s, flags=re.I)
    for _ in range(30):
        temps = list(find_templates(s))
        if not temps:
            break
        out = []
        last = 0
        for a, b, c in temps:
            out.append(s[last:a])
            out.append(_unwrap_template(c))
            last = b
        out.append(s[last:])
        s2 = ''.join(out)
        if s2 == s:
            break
        s = s2
    s = s.replace('{{=}}', '=').replace('{{!}}', '|')
    s = re.sub(r'\[\[(?:File|文件|Image):[^\]]*\]\]', '', s)
    s = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\[\[([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\[https?://[^\]]*\]', '', s)
    s = s.replace("'''", '').replace("''", '')
    s = re.sub(r'</?(?:span|div|p|sup|sub|b|i|u|small|big|center|font|ref|references|nowiki|br|hr|ruby|rt|rp|table|tr|td|th|tbody|thead|ul|ol|li|a|img|style|strong|em|code|poem|blockquote|tabber)(?:\s[^>]*)?/?>', '', s, flags=re.I)
    s = s.replace('{{=}}', '=').replace('{{!}}', '|')
    s = re.sub(r'\n{2,}', '\n', s)
    s = re.sub(r'[ \t]+', ' ', s)
    return s.strip()

def sv(v):
    return clean_wiki(v).strip()

def parse_template_raw(c):
    """Parse a template body with safe handling of stray '=' inside positional values."""
    return parse_template_content(c)

# ---------------- collectibles ----------------
BADGE_RE = re.compile(r'\{\{收藏品/角标\|([^}|]+)\}\}')

def parse_collectibles(text):
    # locate section headings and templates in order
    matches = list(find_templates(text))
    events = []
    for s, e, c in matches:
        head = c.split('|', 1)[0].split('\n', 1)[0].strip()
        if head == '收藏品':
            t = parse_template_content(c)
            if 'ID' in t['named'] and '名称' in t['named']:
                events.append((s, t, c))
    items = []
    for s, t, c in events:
        pre = text[:s]
        hs = re.findall(r'^==\s*([^=\n]+?)\s*==\s*$', pre, re.M)
        group = hs[-1].strip() if hs else ''
        n = t['named']
        badge_raw = n.get('角标', '')
        badges = BADGE_RE.findall(badge_raw)
        raw_template = c.strip()
        # unwrap badge templates via clean too
        price = sv(n.get('售价', ''))
        rarity = sv(n.get('稀有度', ''))
        items.append({
            'id': sv(n.get('ID', '')),
            'name': sv(n.get('名称', '')),
            'iconId': sv(n.get('iconId', '')),
            'rarity': rarity,
            'rarity_label': {'0': '低', '1': '中', '2': '高'}.get(rarity, rarity),
            'price': int(price) if price.isdigit() else price,
            'group': group,
            'effect': sv(n.get('效果', '')),
            'description': sv(n.get('描述', '')),
            'condition': sv(n.get('条件', '')),
            'acquisition': sv(n.get('获取', '')),
            'notes': sv(n.get('备注', '')),
            'badges': badges,
            'badge_raw': badge_raw.strip() if badge_raw else '',
            'raw': raw_template,
        })
    items.sort(key=lambda x: int(x['id']) if x['id'].isdigit() else 9999)
    return items

# ---------------- stages ----------------
FLOOR_ROMAN = {'1': 'I', '2': 'II', '3': 'III', '4': 'IV', '5': 'V', '6': 'VI'}

def parse_stage_list(text):
    """Parse section 水月与深蓝之树 of 关卡一览/活动关卡."""
    cat = ''
    floor = ''
    out = []
    seen = set()
    for line in text.splitlines():
        if 'ISW-NO<br>一般作战' in line:
            cat = '一般作战/紧急作战'; floor = ''
        elif '险路恶敌' in line and 'ISW-NO' in line:
            cat = '险路恶敌'; floor = ''
        elif 'ISW-DU' in line and '鸭爵与雇员' in line:
            cat = '鸭爵与雇员'; floor = ''
        elif 'ISW-SP' in line and '特殊挑战' in line:
            cat = '特殊挑战'; floor = ''
        elif 'ISW-SP' in line and '坎诺特的挑战' in line:
            cat = '坎诺特的挑战'; floor = ''
        m = re.search(r'集成战略_3_层级_([0-9]+|未知)\.png', line)
        if m:
            floor = FLOOR_ROMAN.get(m.group(1), m.group(1))
        for lm in re.finditer(r'\[\[([^\]|]+)', line):
            title = lm.group(1).strip()
            if not title.startswith('ISW-') or title in seen:
                continue
            seen.add(title)
            dlc = 'Ⅱ' if '[Ⅱ]' in line else ''
            out.append({'title': title, 'category': cat, 'floor': floor, 'dlc': dlc})
    return out

def parse_stage(text):
    stage = {'name': '', 'code': '', 'id': '', 'desc': '', 'normal': {}, 'emergency': [],
             'enemies': [], 'devices': [], 'intel': '', 'special_terrain': {}}
    for s, e, c in find_templates(text):
        t = parse_template_content(c)
        nm = t['name']
        n = t['named']
        if nm == '普通关卡信息':
            info = {
                'code': sv(n.get('关卡代号', '')), 'name': sv(n.get('关卡名', '')),
                'id': sv(n.get('关卡id', '')), 'type': sv(n.get('关卡类型', '')),
                'difficulty': sv(n.get('关卡难度', '')),
                'unlock': sv(n.get('解锁条件', '')), 'recommend_level': sv(n.get('推荐等级', '')),
                'region': sv(n.get('所属区域', '')),
                'deploy_limit': sv(n.get('部署上限', '')), 'initial_cost': sv(n.get('初始COST', '')),
                'cost_limit': sv(n.get('COST上限', '')), 'life_points': sv(n.get('目标点耐久', '')),
                'enemy_count': sv(n.get('敌人数量', '')), 'map_size': sv(n.get('地图大小', '')),
                'min_time': sv(n.get('最短用时', '')), 'desc': sv(n.get('关卡描述', '')),
                'intel': sv(n.get('情报', '')),
                'special_terrain': sv(n.get('特殊地形效果', '')),
                'terrain_tag': sv(n.get('地形tag', '')),
                'cost': sv(n.get('作战消耗', '')), 'drill_cost': sv(n.get('演习消耗', '')),
            }
            stage['normal'] = info
            stage['name'] = info['name']; stage['code'] = info['code']; stage['id'] = info['id']
            stage['desc'] = info['desc']; stage['intel'] = info['intel']
        elif nm in ('突袭关卡信息', '险路恶敌信息', '追猎关卡信息'):
            stage['emergency'].append({
                'template': nm, 'subtype': sv(n.get('子类型', nm)),
                'code': sv(n.get('关卡代号', '')), 'name': sv(n.get('关卡名', '')),
                'difficulty': sv(n.get('关卡难度', '')),
                'deploy_limit': sv(n.get('部署上限', '')),
                'initial_cost': sv(n.get('初始COST', '')),
                'cost_limit': sv(n.get('COST上限', '')),
                'desc': sv(n.get('关卡描述', '')),
                'intel': sv(n.get('情报', '')),
                'special_terrain': sv(n.get('特殊地形效果', '')),
            })
        elif nm == '敌方情报':
            nums = sorted({int(m.group(1)) for k in n for m in [re.match(r'敌人(\d+)$', k)] if m})
            for i in nums:
                name = sv(n.get(f'敌人{i}', ''))
                if not name:
                    continue
                extra = {k: sv(v) for k, v in n.items() if k.startswith(f'敌人{i}') and len(k) > len(f'敌人{i}') and not k.startswith(f'敌人{i}数量') and not k.startswith(f'敌人{i}级别')}
                # remove 数量/级别 keys from extra
                extra = {k: v for k, v in extra.items() if k not in (f'敌人{i}数量', f'敌人{i}级别', f'敌人{i}数量下限')}
                stage['enemies'].append({
                    'name': name,
                    'display_name': sv(n.get(f'敌人{i}显示名', '')),
                    'count': sv(n.get(f'敌人{i}数量', '')),
                    'min_count': sv(n.get(f'敌人{i}数量下限', '')),
                    'level': sv(n.get(f'敌人{i}级别', '')),
                    'extra': extra,
                })
        elif nm == '关卡装置':
            dev = {k: sv(v) for k, v in n.items()}
            stage['devices'].append({
                'name': dev.get('装置名称', ''), 'level': dev.get('装置等级', ''),
                'skill': dev.get('装置技能', ''), 'note': dev.get('备注', ''),
                'detail': dev,
            })
    return stage

# ---------------- events ----------------
def parse_event_scenes(val):
    scenes = []
    for s, e, c in find_templates(val):
        if c.startswith('ISEvent/scene'):
            sc = parse_template_content(c)
            n = sc['named']
            # sanitize stray top-level keys (caused by literal '=' in some values)
            named = {}
            for k, v in n.items():
                if k in ('floor', 'etype', 'edesc', 'image') or k.startswith('图像'):
                    named[k] = v
            options = []
            if '选项' in n:
                for _, _, oc in find_templates(n['选项']):
                    if not oc.startswith('ISEvent/choose'):
                        continue
                    o = parse_template_content(oc)
                    on = o['named']
                    opts = o['pos']
                    options.append({
                        'mode': sv(opts[0]) if len(opts) > 0 else '',
                        'label': sv(opts[1]) if len(opts) > 1 else '',
                        'icon': sv(opts[2]) if len(opts) > 2 else '',
                        'desc': sv(on.get('desc1', '')),
                        'extra': sv(on.get('desc2', '')),
                        'dest': sv(on.get('dest', '')),
                        'subChoose': sv(on.get('subChoose', '')),
                    })
            pos = sc['pos']
            scenes.append({
                'nav': sv(pos[0]) if len(pos) > 0 else '',
                'image': sv(pos[1]) if len(pos) > 1 else '',
                'name': sv(pos[2]) if len(pos) > 2 else '',
                'text': sv(pos[3]) if len(pos) > 3 else '',
                'floor': sv(named.get('floor', '')),
                'etype': sv(named.get('etype', '')),
                'edesc': sv(named.get('edesc', '')),
                'options': options,
                'raw': c.strip(),
            })
    return scenes

def parse_events(text):
    roots = [parse_template_content(c) for _, _, c in find_templates(text) if c.startswith('ISEvent|')]
    out = []
    for root in roots:
        for key, val in root['named'].items():
            if not key.startswith('事件'):
                continue
            num = key[2:]
            scenes = parse_event_scenes(val)
            if not scenes:
                continue
            first = scenes[0]
            title = first['name'] or key
            etype = first['etype'] or '不期而遇'
            floors = first['floor']
            notes = [first['edesc']] if first['edesc'] else []
            # link dest -> scene index/title
            for idx, sc in enumerate(scenes):
                for o in sc['options']:
                    d = o.get('dest', '')
                    if d.isdigit():
                        di = int(d)
                        if 0 <= di < len(scenes):
                            o['dest_index'] = di
                            o['dest_scene'] = scenes[di]['nav'] or scenes[di]['name']
                        else:
                            o['dest_index'] = None
                            o['dest_scene'] = ''
                    else:
                        o['dest_index'] = None
                        o['dest_scene'] = ''
            out.append({
                'key': key,
                'number': int(num) if num.isdigit() else None,
                'title': title,
                'type': etype,
                'floors': floors,
                'description': first['text'],
                'notes': notes,
                'options': first['options'],
                'outcomes': [{
                    'index': i,
                    'scene': sc['nav'],
                    'image': sc['image'],
                    'title': sc['name'],
                    'text': sc['text'],
                    'options': sc['options'],
                } for i, sc in enumerate(scenes) if i > 0],
                'scenes': [{
                    'index': i,
                    'nav': sc['nav'],
                    'image': sc['image'],
                    'name': sc['name'],
                    'text': sc['text'],
                    'floor': sc['floor'],
                    'etype': sc['etype'],
                    'notes': [sc['edesc']] if sc['edesc'] else [],
                    'options': sc['options'],
                } for i, sc in enumerate(scenes)],
                'raw': first['raw'],
            })
    out.sort(key=lambda e: (e['number'] is None, e['number'] or 0))
    return out
