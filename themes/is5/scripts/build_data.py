#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parse archived PRTS wikitext for Arknights IS5 (萨卡兹的无终奇语) into structured JSON."""
import re, json, glob, sys
from pathlib import Path
from collections import Counter, OrderedDict

ROOT = Path('/tmp/opencode/is5-scrape')
sys.path.insert(0, str(ROOT / 'scripts'))
from parse_templates import find_templates, parse_template_content
from parse_all import clean_wiki, sv

RAW = ROOT / 'raw' / 'templates'
OUT = ROOT / 'data' / 'json'
OUT.mkdir(parents=True, exist_ok=True)

def wfile(name):
    return (RAW / f'{name}.wiki').read_text(encoding='utf-8')

def cw(v):
    return sv(v) if v is not None else ''

def multiline(v):
    s = clean_wiki(v)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()

def clean_extra(v):
    raw = '' if v is None else str(v)
    raw = raw.replace('{{mdi|arrow-right}}', '→').replace('{{mdi|arrow-down}}', '↓').replace('{{mdi|arrow-up}}', '↑')
    for _ in range(6):
        raw = re.sub(r'\{\{修正\|([^{}|]+)(?:\|[^{}]*)?\}\}', r'\1', raw)
    s = multiline(raw)
    for _ in range(6):
        old = s
        s = re.sub(r'\{\{(?:color|colour|colored)\s*\|[^{}]*?\|([^{}]*)\}\}', r'\1', s)
        s = re.sub(r'\{\{修正\|([^{}|]+)(?:\|[^{}]*)?\}\}', r'\1', s)
        s = re.sub(r'\{\{mdi\|[^{}]*\}\}', '', s)
        s = re.sub(r'\{\{fa\|[^{}]*\}\}', '', s)
        s = re.sub(r'\{\{锚点\|[^{}]*\}\}', '', s)
        s = re.sub(r'\{\{[^{}]*\}\}', '', s)
        s = re.sub(r"style=\"[^\"]*\"\s*\|", '', s)
        s = re.sub(r'colspan=\d+\s*\|', '', s)
        if s == old:
            break
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()

def parse_int(s, default=None):
    m = re.search(r'-?\d+', str(s))
    return int(m.group()) if m else default

# ------------------------------------------------------------------
# 1. EVENTS
# ------------------------------------------------------------------
EVENT_TYPE_PREFIX = {
    'res': '不期而遇', 'normal': '不期而遇', 'bat': '不期而遇', 'rec': '不期而遇',
    'relic': '不期而遇', 'pick': '不期而遇', 'fin2': '不期而遇', 'fin3': '不期而遇',
    'fin4': '不期而遇', 'spring': '不期而遇',
    'fin1': '命运所指', 'end1': '命运所指', 'eportal1': '命运所指', 'end2': '命运所指',
}
def infer_event_type(key, scenes):
    etype = scenes[0]['named'].get('etype', '').strip() if scenes and scenes[0]['named'].get('etype') else ''
    if etype:
        return sv(etype)
    suffix = key.replace('事件', '')
    if suffix in EVENT_TYPE_PREFIX:
        return EVENT_TYPE_PREFIX[suffix]
    if suffix.startswith('ent'): return '兴致盎然'
    if suffix.startswith('sala'): return '狭路相逢'
    if suffix.startswith('scout'): return '先行一步'
    if suffix.startswith('sacrifice'): return '失与得'
    if suffix.startswith('chest'): return '得偿所愿'
    if suffix.startswith('nportal'): return '思维边界'
    if suffix.startswith('rest'): return '安全的角落'
    if suffix.startswith('egg'): return '？？？'
    if suffix in ('fin1', 'end1', 'end2', 'eportal1'): return '命运所指'
    return '不期而遇'

def parse_choose(oc):
    o = parse_template_content(oc)
    pos = o['pos']; n = o['named']
    mode = sv(pos[0]) if len(pos) > 0 else ''
    label = sv(pos[1]) if len(pos) > 1 else ''
    icon = sv(pos[2]) if len(pos) > 2 else ''
    desc1 = multiline(n.get('desc1', ''))
    desc2 = multiline(n.get('desc2', ''))
    dest = sv(n.get('dest', ''))
    # For guide options the descriptive/condition text lives in desc1, label is the branch label
    result = '' if mode == 'desc' else desc1
    requirement = desc2
    if mode == 'desc':
        result = desc1
    if mode == 'guide' and not requirement:
        requirement = desc1
    return {
        'mode': mode, 'label': label, 'icon': icon, 'iconId': sv(n.get('iconId', '')),
        'result': result, 'requirement': requirement, 'dest': dest,
        'desc1_raw': n.get('desc1', ''), 'desc2_raw': n.get('desc2', ''),
        'pos_extra': [sv(x) for x in pos[3:]],
        'raw': oc,
    }

def parse_events():
    text = wfile('萨卡兹的无终奇语__事件一览')
    outer = [c for _, _, c in find_templates(text) if c.startswith('ISEvent|')][0]
    root = parse_template_content(outer)
    events = []
    total_options = 0
    for key, val in root['named'].items():
        if not key.startswith('事件'):
            continue
        scene_tpls = [parse_template_content(c) for _, _, c in find_templates(val)
                      if c.startswith('ISEvent/scene')]
        if not scene_tpls:
            continue
        scenes = []
        for idx, sc in enumerate(scene_tpls):
            pos = sc['pos']; named = sc['named']
            label = sv(pos[0]) if len(pos) > 0 else ''
            image = sv(pos[1]) if len(pos) > 1 else ''
            title = sv(pos[2]) if len(pos) > 2 else ''
            desc = multiline(pos[3]) if len(pos) > 3 else ''
            opts = []
            if '选项' in named:
                for _, _, oc in find_templates(named['选项']):
                    if not oc.startswith('ISEvent/choose'):
                        continue
                    opts.append(parse_choose(oc))
            scenes.append({
                'index': idx, 'label': label, 'image': image, 'title': title,
                'text': desc,
                'etype': sv(named.get('etype', '')),
                'floor': sv(named.get('floor', '')),
                'edesc': multiline(named.get('edesc', '')),
                'options': opts,
                'other_named': {k: multiline(v) for k, v in named.items() if k not in ('etype', 'floor', 'edesc', '选项')},
            })
            total_options += len(opts)
        first = scenes[0]
        # floor may be in first scene named or raw fallback
        floors = first['floor']
        if not floors:
            m = re.search(r'floor=([^|}\n]+)', val)
            if m: floors = m.group(1).strip()
        floors_list = [x.strip() for x in re.split(r'[,，]', floors) if x.strip()] if floors else []
        etype = infer_event_type(key, [{'named': {'etype': first['etype']}}])
        notes = [first['edesc']] if first['edesc'] else []
        events.append({
            'key': key,
            'title': first['title'],
            'type': etype,
            'floors': floors,
            'floors_list': floors_list,
            'description': first['text'],
            'image': first['image'],
            'notes': notes,
            'options': first['options'],
            'scenes': scenes,
            'outcomes': [
                {'index': s['index'], 'label': s['label'], 'title': s['title'], 'text': s['text'], 'options': s['options']}
                for s in scenes[1:]
            ],
            'scene_count': len(scenes),
            'option_count': sum(len(s['options']) for s in scenes),
        })
    return events, total_options

# ------------------------------------------------------------------
# 2. COLLECTIBLES
# ------------------------------------------------------------------
def parse_badges(raw):
    return re.findall(r'\{\{收藏品/角标\|([^|}]+)', raw or '')

def parse_collectibles():
    text = wfile('萨卡兹的无终奇语__想象实体图鉴')
    # split sections retaining headings
    parts = re.split(r'\n==([^=\n]+)==\n', text)
    cat_map = OrderedDict()
    items = []
    for i in range(1, len(parts), 2):
        heading = parts[i].strip(); body = parts[i+1]
        m = re.match(r'No\.[0-9\-]+\s*(.+)', heading)
        if not m:
            continue
        cat = m.group(1).strip()
        n_before = len(items)
        for _, _, c in find_templates(body):
            t = parse_template_content(c)
            if t['name'] != '收藏品':
                continue
            n = t['named']
            if 'ID' not in n or '名称' not in n:
                continue
            badges = parse_badges(n.get('角标', ''))
            item = {
                'id': sv(n.get('ID', '')),
                'name': sv(n.get('名称', '')),
                'category': cat,
                'category_heading': heading,
                'iconId': sv(n.get('iconId', '')),
                'rarity': parse_int(sv(n.get('稀有度', '')), sv(n.get('稀有度', ''))),
                'rarity_raw': sv(n.get('稀有度', '')),
                'price': sv(n.get('售价', '')),
                'badges': badges,
                'badge_raw': n.get('角标', ''),
                'effect': multiline(n.get('效果', '')),
                'description': multiline(n.get('描述', '')),
                'condition': multiline(n.get('条件', '')),
                'acquisition': multiline(n.get('获取', '')),
                'acquisition_method': multiline(n.get('获取方式', '')),
                'note': multiline(n.get('备注', '')),
                'theme': sv(n.get('主题', '')),
                'raw': c,
            }
            items.append(item)
        cat_map[cat] = {'heading': heading, 'count': len(items) - n_before}
    # validate IDs 001..296
    ids = [x['id'] for x in items]
    assert len(ids) == len(set(ids)), 'duplicate collectible ids'
    missing = [f'{i:03d}' for i in range(1, 297) if f'{i:03d}' not in ids]
    if missing:
        print('WARN missing collectible ids:', missing)
    return items, cat_map

# ------------------------------------------------------------------
# 3. THOUGHTS (遗愿/灵感/构想)
# ------------------------------------------------------------------
def parse_thoughts():
    text = wfile('萨卡兹的无终奇语__佚散思维辑录')
    parts = re.split(r'\n==([^=\n]+)==\n', text)
    out = []
    for i in range(1, len(parts), 2):
        group = parts[i].strip(); body = parts[i+1]
        if group == '思绪导航':
            continue
        for _, _, c in find_templates(body):
            t = parse_template_content(c)
            if t['name'] != ':萨卡兹的无终奇语/思绪':
                continue
            n = t['named']
            name = sv(n.get('名称', ''))
            out.append({
                'id': name,
                'name': name,
                'category': group,
                'rarity': parse_int(sv(n.get('稀有度', ''))),
                'item_rarity': sv(n.get('道具稀有度', '')),
                'load': parse_int(sv(n.get('负荷', ''))),
                'price': sv(n.get('售价', '')),
                'effect': multiline(n.get('效果', '')),
                'description': multiline(n.get('描述', '')),
                'condition': multiline(n.get('条件', '')),
                'acquisition': multiline(n.get('获取', '')),
                'note': multiline(n.get('备注', '')),
                'badges': parse_badges(n.get('角标', '')),
                'icon_file': f'思绪_{name}.png',
                'raw': c,
            })
    return out

# ------------------------------------------------------------------
# 4. STAGES
# ------------------------------------------------------------------
def stage_meta_from_list():
    text = wfile('关卡一览__活动关卡')
    sec = text.split('==萨卡兹的无终奇语==')[1].split('\n==', 1)[0]
    cat = ''; floor = ''
    meta = OrderedDict()
    for line in sec.splitlines():
        if line.startswith('!colspan'):
            newcat = ''
            if '一般作战' in line: newcat = '一般作战/紧急作战'
            elif '险路恶敌' in line: newcat = '险路恶敌'
            elif '鸭爵与雇员' in line: newcat = '鸭爵与雇员'
            elif '狭路相逢' in line: newcat = '狭路相逢'
            elif '特殊挑战' in line: newcat = '特殊挑战'
            elif '坎诺特的挑战' in line: newcat = '坎诺特的挑战'
            if newcat:
                cat = newcat; floor = ''
        mf = re.search(r'集成战略_5_层级_([0-9]+b?|未知)\.png', line)
        if mf:
            floor = mf.group(1)
        if '[[' not in line:
            continue
        for lm in re.finditer(r'\[\[([^|\[\]]+)', line):
            t = lm.group(1).strip()
            if 'ISW' in t or '?' in t:
                if t in meta:
                    continue
                meta[t] = {
                    'title': t,
                    'category': cat,
                    'floor': floor,
                    'floor_label': (f'第{floor}层' if floor not in ('', '未知') else ('未知' if floor == '未知' else '')),
                    'expansion': 'Ⅱ' if 'Ⅱ' in line else ('Ⅰ' if 'Ⅰ' in line else 'base'),
                    'challenge': 'flag' in line,
                    'rolling_ancestor_variant': 'bullseye' in line,
                }
    return meta

def parse_stage_file(title, meta):
    safe = title.replace('/', '_').replace('?', '_')
    path = ROOT / 'raw' / 'raw_stages' / f'{safe}.wiki'
    base = {
        'title': title,
        'name': meta.get('name', ''),
        'code': meta.get('code', ''),
        'id': meta.get('id', ''),
        'category': meta.get('category', ''),
        'floor': meta.get('floor', ''),
        'expansion': meta.get('expansion', 'base'),
        'challenge': meta.get('challenge', False),
        'rolling_ancestor_variant': meta.get('rolling_ancestor_variant', False),
        'desc': meta.get('desc', ''),
    }
    if not path.exists():
        base['missing_source_page'] = True
        base['note'] = 'PRTS stage list links to [[(ISW-DF_%3F%3F%3F)]]; the page title is invalid/does not exist on PRTS, so enemy list and map preview are unavailable.'
        base['normal'] = {}
        base['emergency'] = []
        base['enemies'] = []
        base['enemy_groups'] = []
        base['devices'] = []
        base['summon_sequences'] = []
        return base
    text = path.read_text(encoding='utf-8')
    # map line number -> section/group label
    lines = text.splitlines(keepends=True)
    line_starts = []
    off = 0
    for ln in lines:
        line_starts.append(off); off += len(ln)
    def line_of(pos):
        import bisect
        return bisect.bisect_right(line_starts, pos) - 1
    # compute group label per line
    groups_at_line = []
    cur_group = ''
    for ln in lines:
        st = ln.strip()
        if st.startswith('===') and st.endswith('==='):
            cur_group = st.strip('=').strip()
        elif st.startswith('==') and st.endswith('=='):
            h = st.strip('=').strip()
            cur_group = '' if h in ('敌方情报', '普通', '紧急作战', '地图装置', '环境调控装置', '注释与链接') else h
        elif st.endswith('=') and not st.startswith(('|', '{', '[', '<')) and not st.startswith('==') and len(st) <= 20:
            cur_group = st[:-1].strip()
        groups_at_line.append(cur_group)
    normal = {}
    emergency = []
    enemy_groups = []
    devices = []
    summons = []
    for s0, e0, c in find_templates(text):
        t = parse_template_content(c); n = t['named']; name = t['name']
        if name == '普通关卡信息':
            normal = {k: clean_extra(v) for k, v in n.items()}
        elif name in ('突袭关卡信息', '险路恶敌信息', '紧急作战信息'):
            emergency.append({
                'template': name,
                'subtype': sv(n.get('子类型', name)),
                'info': {k: clean_extra(v) for k, v in n.items()},
            })
        elif name == '敌方情报':
            gi = line_of(s0)
            grp = groups_at_line[gi] if 0 <= gi < len(groups_at_line) else ''
            nums = sorted({int(m.group(1)) for k in n for m in [re.match(r'敌人(\d+)(?:\D|$)', k)] if m})
            enemies = []
            for num in nums:
                ename = sv(n.get(f'敌人{num}', ''))
                if not ename:
                    continue
                stats = {}
                for k, v in n.items():
                    m = re.match(rf'^敌人{num}(?!\d)(.*)$', k)
                    if m and m.group(1) != '':
                        stats[m.group(1)] = clean_extra(v)
                enemies.append({
                    'slot': num,
                    'name': ename,
                    'display_name': stats.pop('显示名', ''),
                    'count': stats.pop('数量', ''),
                    'min_count': stats.pop('数量下限', ''),
                    'level': stats.pop('级别', ''),
                    'stats': stats,
                })
            if enemies:
                enemy_groups.append({'group': grp or 'default', 'enemies': enemies})
        elif name == '关卡装置':
            dev = {k: clean_extra(v) for k, v in n.items()}
            dev['_section'] = (groups_at_line[line_of(s0)] if line_of(s0) < len(groups_at_line) else '')
            devices.append(dev)
        elif name == '敌人召唤序列':
            summons.append({k: clean_extra(v) for k, v in n.items()})
    def norm_info(info):
        keymap = {
            '关卡代号': 'code', '关卡名': 'name', '关卡id': 'id', '关卡类型': 'type',
            '关卡难度': 'difficulty', '解锁条件': 'unlock_condition', '推荐等级': 'recommended_level',
            '所属区域': 'region', '部署上限': 'deploy_limit', '初始COST': 'initial_cost',
            'COST上限': 'cost_limit', '目标点耐久': 'life_points', '敌人数量': 'enemy_count',
            '地图大小': 'map_size', '最短用时': 'min_time', '关卡描述': 'desc',
            '作战消耗': 'cost', '演习消耗': 'drill_cost', '情报': 'intel',
            '特殊地形效果': 'special_terrain', '特殊地图': 'special_map', '第二区域': 'second_region',
            '第三区域': 'third_region', '子类型': 'subtype', '无忧觉': 'wuyoujue',
        }
        return {keymap.get(k, k): v for k, v in info.items()}
    base['normal'] = norm_info(normal)
    base['emergency'] = [{'template': e['template'], 'subtype': e['subtype'], **norm_info(e['info']),
                          'info': e['info']} for e in emergency]
    base['enemy_groups'] = enemy_groups
    # flattened convenience list (tag each with group)
    flat = []
    for g in enemy_groups:
        for en in g['enemies']:
            ee = dict(en); ee['group'] = g['group']; flat.append(ee)
    base['enemies'] = flat
    base['devices'] = devices
    base['summon_sequences'] = summons
    base['name'] = base['normal'].get('name', '') or meta.get('name', '')
    base['code'] = base['normal'].get('code', '') or meta.get('code', '')
    base['id'] = base['normal'].get('id', '') or meta.get('id', '')
    base['desc'] = base['normal'].get('desc', '')
    return base

def quickcheck_parse(fname):
    text = wfile(fname)
    out = {}
    for line in text.splitlines():
        if '[[' not in line:
            continue
        m = re.search(r'\[\[([^|\]]+)(?:\|.*?)?\]\]：(.*)$', line)
        if not m:
            # nested templates in display: capture target then value after last ']]：'
            m2 = re.search(r'\[\[([^|\[\]]+)', line)
            pos = line.rfind(']]：')
            if m2 and pos != -1:
                out[m2.group(1).strip()] = multiline(line[pos+3:])
            continue
        out[m.group(1).strip()] = multiline(m.group(2))
    return out

def parse_stages():
    meta = stage_meta_from_list()
    # enrich meta from stage pages (id/code/name)
    for title, m in meta.items():
        safe = title.replace('/', '_').replace('?', '_')
        path = ROOT / 'raw' / 'raw_stages' / f'{safe}.wiki'
        if path.exists():
            txt = path.read_text(encoding='utf-8')
            for _, _, c in find_templates(txt):
                if c.startswith('普通关卡信息'):
                    n = parse_template_content(c)['named']
                    m['id'] = sv(n.get('关卡id', ''))
                    m['code'] = sv(n.get('关卡代号', ''))
                    m['name'] = sv(n.get('关卡名', ''))
                    m['desc'] = multiline(n.get('关卡描述', ''))
                    break
    stages = [parse_stage_file(t, m) for t, m in meta.items()]
    era = quickcheck_parse('萨卡兹的无终奇语__年代之刺速查')
    counts = quickcheck_parse('萨卡兹的无终奇语__关卡敌人数量速查')
    for s in stages:
        s['era_thorns_quickcheck'] = era.get(s['title'], '')
        s['enemy_count_quickcheck'] = counts.get(s['title'], '')
    return stages, era, counts

# ------------------------------------------------------------------
# 5. SQUADS, DIFFICULTIES
# ------------------------------------------------------------------
def parse_squads():
    text = wfile('萨卡兹的无终奇语')
    start = text.index('! 分队 !! 效果 !! 解锁条件')
    block = text[start:]
    end = block.index('|}\n<references/>')
    block = block[:end]
    rows = re.split(r'\n\|-', block)
    squads = []
    for row in rows:
        m = re.search(r'集成战略 分队 (\d+)\.png.*?<br>(.*)', row)
        if not m:
            continue
        sid = int(m.group(1))
        first_line = row.split('\n')[1] if '\n' in row else ''
        # name is on the line with icon
        name_line = [l for l in row.split('\n') if '集成战略 分队' in l][0]
        name = multiline(name_line.split('<br>', 1)[1]) if '<br>' in name_line else ''
        name = re.sub(r'\s+', ' ', name).strip()
        rest = row.split(name_line, 1)[1].strip()
        # rest may start with '|'
        rest = rest.lstrip('|').strip()
        # split by '||' at top-level-ish: effect || unlock
        parts = rest.split('||')
        if len(parts) >= 2:
            effect = clean_extra(parts[0])
            unlock = clean_extra('||'.join(parts[1:]))
        else:
            lines = [l for l in rest.split('\n') if l.strip()]
            effect = clean_extra(lines[0]) if lines else ''
            unlock = clean_extra(lines[1]) if len(lines) > 1 else ''
        effect = effect.strip('|').strip()
        unlock = unlock.strip('|').strip()
        # expansion label
        if sid in (22, 23, 24): exp = '内容拓展·Ⅰ'
        elif sid == 25: exp = '内容拓展·Ⅱ'
        elif sid in (19, 20, 21): exp = 'base (历史重构解锁)'
        else: exp = 'base'
        squads.append({'id': sid, 'name': name, 'effect': effect, 'unlock': unlock, 'expansion': exp})
    return squads

def parse_difficulties():
    text = wfile('萨卡兹的无终奇语')
    lines = text.splitlines()
    # find table start line with '| 0 ' after '! 思维负担'
    start = next(i for i, l in enumerate(lines) if l.startswith('! 思维负担'))
    end = next(i for i in range(start, len(lines)) if lines[i].strip() == '|}')
    rows = '\n'.join(lines[start+1:end]).split('\n|-')
    diffs = []
    for row in rows:
        cells = [c.strip() for c in row.split('\n') if c.strip() and not c.strip().startswith('|-')]
        # remove leading '|' from cells? Keep raw
        if not cells:
            continue
        text_row = '\n'.join(cells)
        if '直面魂灵' not in text_row:
            continue
        # extract 7 logical cells by splitting on lines starting with '|' (not '|-')
        logical = []
        cur = []
        for l in cells:
            if l.startswith('|') and not l.startswith('|}'):
                if cur: logical.append('\n'.join(cur))
                cur = [l[1:].strip() if l.startswith('|') and not l.startswith('| style') and not l.startswith('| {{') and not l.startswith('| {{color') else l.lstrip('|').strip()]
            else:
                cur.append(l)
        if cur: logical.append('\n'.join(cur))
        # Simpler: regex over row for name, level, then cells
        mname = re.search(r"'''(直面魂灵[^']*)'''", row)
        if not mname: continue
        dname = sv(mname.group(1))
        # find the level cell: first standalone number after name line
        after = row[mname.end():]
        mlvl = re.search(r'\n\|\s*(?:<span[^>]*>)?\s*(?:\'\'\')?(\d+)(?:\'\'\')?\s*(?:</span>)?\s*\n', after)
        lvl = int(mlvl.group(1)) if mlvl else None
        # condition: line starting '| style="text-align:left;"'
        mcond = re.search(r'\| style="text-align:left;"[^|]*\|\s*(.*)', after)
        # above only captures rest of first line; gather until next line starting '|' with score pattern
        diffs.append({'name': dname, 'level': lvl, 'raw_row': row.strip()})
    # Post-process raw rows more reliably by table columns using wikitext splitting on lines
    # (kept raw_row plus parsed fields below)
    parsed = []
    for d in diffs:
        row = d['raw_row']
        # split row into cells at lines beginning with '|' (but not '|-')
        cell_lines = []
        cur = None
        for l in row.split('\n'):
            if l.startswith('|') and not l.startswith('|-'):
                if cur is not None: cell_lines.append(cur)
                cur = l[1:].strip()
            elif cur is not None:
                cur += '\n' + l
        if cur is not None: cell_lines.append(cur)
        if len(cell_lines) < 7:
            parsed.append(d); continue
        # columns: icon, name, level, condition, score, enemy_diff, era, burden? Actually 7 cells includes icon+name.. total 7? Let's map from end: burden=last, era=last-1, enemy=last-2, score=last-3, condition=last-4, level=last-5, name=last-6, icon=first
        cells = [clean_extra(c) for c in cell_lines]
        d2 = {
            'name': d['name'],
            'level': parse_int(cells[2]),
            'condition': cells[3] if len(cells) > 3 else '',
            'score_efficiency': cells[-4] if len(cells) >= 4 else '',
            'enemy_difficulty': cells[-3] if len(cells) >= 3 else '',
            'era_progress': cells[-2] if len(cells) >= 2 else '',
            'thought_burden': cells[-1],
        }
        parsed.append(d2)
    # dedupe & sort
    out = []
    seen = set()
    for d in parsed:
        if 'level' not in d: continue
        if d.get('level') in seen: continue
        seen.add(d['level']); out.append(d)
    out.sort(key=lambda x: x['level'] if x['level'] is not None else 99)
    return out

# ------------------------------------------------------------------
# 6. REGIONS / NARRATORS / DEEP EXPLORATION / IMPRESSION / NODES / CRAFTING
# ------------------------------------------------------------------
def parse_regions():
    text = wfile('萨卡兹的无终奇语')
    sec = text.split('\n==区域==\n')[1].split('\n==事件节点==\n')[0]
    starts = []
    for m in re.finditer(r'\{\{AKCollapse/title\|\[\[文件:集成战略_5_层级_([^|\]]+?)\.png[^\]]*\]\]\s*([^|}]+?)\|css=', sec):
        if m.group(1) != '未知' or '诡谲断章' in m.group(2):
            starts.append((m.start(), m.group(1), m.group(2).strip()))
    # dedupe by name: keep first occurrence (there are duplicate 诡谲断章/无终安息 subareas)
    seen = {}
    uniq = []
    for s in starts:
        if s[2] not in seen:
            seen[s[2]] = True; uniq.append(s)
    regions = []
    for i, (pos, fnum, name) in enumerate(uniq):
        endpos = uniq[i+1][0] if i+1 < len(uniq) else len(sec)
        block = sec[pos:endpos]
        # Stop at next section marker if last
        quote = ''
        mq = re.search(r"''([^'\n]+)''", block)
        if mq: quote = mq.group(1).strip()
        mn = re.search(r'节点长度：(\d+)\s+最大分支数：(\d+)', block)
        node_len = int(mn.group(1)) if mn else None
        max_branch = int(mn.group(2)) if mn else None
        ml = re.search(r'节点排布：(?:<br/?>)?(.*)', block)
        layout = multiline(ml.group(1)) if ml else ''
        # phrases about exclusions
        ex = re.findall(r'(?:本层中?(?:不会出现|至少出现)[^<\n]*)', block)
        notes = []
        for m in re.finditer(r'(?:本层中?(?:不会出现|至少出现)[^<\n]*)', block):
            notes.append(m.group(0).strip())
        # lose / ending entries
        area_ends = []
        for me in re.finditer(r'\{\{ISArea/end\|class=([a-z0-9_]+)\s*\|([^|]*)\|(.*?)\n\}\}', block, re.S):
            cls = me.group(1); title = sv(me.group(2)); rest = multiline(me.group(3))
            area_ends.append({'class': cls, 'title': title, 'text': rest})
        # unlock steps: every 进入方式 block in this floor
        unlock_blocks = []
        for mrow in re.finditer(r"'''进入方式'''(.*?)(?=\n</div>|\Z)", block, re.S):
            steps = []
            for line in mrow.group(1).splitlines():
                line = line.strip()
                if line.startswith('*'):
                    steps.append(clean_extra(line.lstrip('*').strip()))
            if steps:
                unlock_blocks.append(steps)
        unlock_steps = [st for blk in unlock_blocks for st in blk]
        ending_unlock = []
        ending_classes = [ae['class'] for ae in area_ends if ae['class'].startswith('end') and ae['class'] != 'end_death']
        for cls, blk in zip(ending_classes, unlock_blocks):
            ending_unlock.append({'ending_class': cls, 'steps': blk})
        # clean block for readable text (strip widget/css chunk if present)
        clean_block = multiline(block)
        regions.append({
            'name': name,
            'floor_code': fnum,
            'floor_label': ('第' + fnum + '层') if fnum not in ('未知',) else '特殊隐藏层',
            'quote': quote,
            'node_length': node_len,
            'max_branches': max_branch,
            'layout': layout,
            'notes': notes,
            'endings': area_ends,
            'unlock_steps': unlock_steps,
            'ending_unlock': ending_unlock,
            'raw_text': clean_block,
        })
    # Attach 诡谲断章 generic description from before first floor if missing
    m = re.search(r'\{\{AKCollapse/title\|\[\[文件:集成战略_5_层级_未知\.png\|link=\]\] 诡谲断章\|(.*?)\n(?=\{\{AKCollapse/title)', sec, re.S)
    generic = None
    if m:
        generic = multiline(m.group(1))
    return regions, generic

def parse_narrators():
    text = wfile('萨卡兹的无终奇语__讲述者列表')
    secs = re.split(r'\n==([^=\n]+)==\n', text)
    out = []
    for i in range(1, len(secs), 2):
        heading = secs[i].strip(); body = secs[i+1]
        mh = re.match(r'(\d{4})年(\d{1,2})月\s+(.+)', heading)
        if not mh: continue
        en = re.search(r"'''([^']+)'''", body)
        quote = re.search(r"<br>''(.*?)''", body)
        links = [x.strip() for x in re.findall(r'\[\[([^|\]]+)(?:\|[^\]]*)?\]\]', body) if not x.startswith(('文件:', '萨卡兹', '集成战略'))]
        operator = links[0] if links else ''
        # fallback from avatar file
        if not operator:
            ma = re.search(r'头像_([^.|]+)\.png', body)
            if ma: operator = ma.group(1)
        # initial collectibles
        cols = []
        for _, _, c in find_templates(body):
            t = parse_template_content(c)
            if t['name'] == '收藏品' and 'ID' in t['named']:
                cols.append({'id': sv(t['named'].get('ID', '')), 'name': sv(t['named'].get('名称', ''))})
        # initial state values from first table: capture label -> value pairs
        state = {}
        for m in re.finditer(r'\|\s*\{\{color\|[^|]+\|([^}]+)\}\}', body.split('====初始收藏品====')[0]):
            pass
        # simpler explicit regexes on first occurrence
        for key, pat in [('target_life', r'目标生命值\s*\n\|\s*\{\{color\|[^|]+\|([^}]+)\}\}'),
                         ('hope', r'希望\s*\n\|\s*\{\{color\|[^|]+\|([^}]+)\}\}'),
                         ('originium', r'源石锭\s*\n\|\s*\{\{color\|[^|]+\|([^}]+)\}\}'),
                         ('squad_limit', r'可携带干员数\s*\n\|\s*\{\{color\|[^|]+\|([^}]+)\}\}'),
                         ('load_limit', r'临界值\s*\n\|\s*\{\{color\|[^|]+\|([^}]+)\}\}'),
                         ('idea', r'构想数量\s*\n\|\s*\{\{color\|[^|]+\|([^}]+)\}\}')]:
            mm = re.search(pat, body)
            if mm: state[key] = sv(mm.group(1))
        # restricted squads
        msq = re.search(r'\{\{月度小队分队限制\|([^}]+)\}\}', body)
        squads = []
        if msq:
            for part in msq.group(1).split(';'):
                if ',' in part:
                    sid, nm = part.split(',', 1)
                    squads.append({'id': parse_int(sid), 'name': nm})
        # recruit class tokens
        recruit = re.findall(r'\{\{:集成战略/快速招募券\|([^}]+)\}\}', body)
        # task
        mtask = re.search(r"'''任务'''\s*\n\|([^\n]+)", body)
        task = multiline(mtask.group(1)) if mtask else ''
        rewards = re.findall(r'\{\{道具图标\|([^|}]+)(?:\|([^|}]*))?(?:\|[^}]*)?\}\}', body)
        rewards = [{'name': r[0], 'amount': r[1]} for r in rewards]
        out.append({
            'month': f'{mh.group(1)}-{int(mh.group(2)):02d}',
            'title': mh.group(3).strip(),
            'title_en': en.group(1).strip() if en else '',
            'quote': quote.group(1).strip() if quote else '',
            'operator': operator,
            'initial_state': state,
            'initial_collectibles': cols,
            'restricted_squads': squads,
            'recruit_classes': recruit,
            'task': task,
            'rewards': rewards,
            'heading': heading,
        })
    return out

def parse_deep_exploration():
    text = wfile('萨卡兹的无终奇语__深入探索')
    # split chapters
    chap_parts = re.split(r'\n==(Chapter\.\d+[^=\n]*)==\n', text)
    entries = []
    for ci in range(1, len(chap_parts), 2):
        chapter = chap_parts[ci].strip(); body = chap_parts[ci+1]
        unlock = ''
        mlock = re.search(r'完成【([^】]+)】分类条目中任意一个调查条目的调查目标以解锁此分类', body)
        if mlock: unlock = f'完成【{mlock.group(1)}】分类条目中任意一个调查条目的调查目标'
        elif '初始解锁' in body: unlock = '初始解锁'
        sub = re.split(r'\n===(.+?)===\n', body)
        for si in range(1, len(sub), 2):
            name = sub[si].strip(); b = sub[si+1]
            quote = re.search(r"''([^'\n]+)''", b)
            img = re.search(r'集成战略_5_深入探索条目_[0-9\-]+\.png', b)
            # parse condition table key-value
            def grab(label):
                # capture cell after label cell
                m = re.search(r"'''" + re.escape(label) + r"'''\s*\n?\|[^|\n]*\|\s*(.*?)(?=\n\|-|\n\|})", b, re.S)
                if not m:
                    m = re.search(r"'''" + re.escape(label) + r"'''\|?\s*\n?\|?\s*(.*?)(?=\n\|-|\n\|})", b, re.S)
                return multiline(m.group(1)) if m else ''
            # simpler row-oriented parse: find lines containing 调查目标 etc and following cell
            def grab_line(label):
                lines = b.splitlines()
                for idx, l in enumerate(lines):
                    if label in l:
                        # sometimes same line contains value after || or cell
                        if '||' in l:
                            return clean_extra(l.split('||', 1)[1])
                        # find next line(s) until '|' cell boundary
                        out = []
                        for j in range(idx+1, min(idx+4, len(lines))):
                            lj = lines[j].strip()
                            if not lj: continue
                            if lj.startswith('|') and not lj.startswith('| style') and not lj.startswith('| colspan') and 'colspan' not in lj:
                                out.append(lj.lstrip('|').strip())
                                break
                            if lj.startswith('|-') or lj.startswith('|}'):
                                break
                        return clean_extra('\n'.join(out))
                return ''
            rewards_raw = b.split('调查报酬')[-1] if '调查报酬' in b else ''
            rewards = [{'name': r[0], 'amount': r[1]} for r in re.findall(r'\{\{道具图标\|([^|}]+)(?:\|([^|}]*))?(?:\|[^}]*)?\}\}', rewards_raw)]
            init_cols = re.findall(r'\{\{收藏品/快捷图标\|(?:&#8238;)?(\d+)', b)
            entries.append({
                'chapter': chapter,
                'chapter_unlock': unlock,
                'name': name,
                'quote': quote.group(1).strip() if quote else '',
                'image': img.group(0) if img else '',
                'goal': grab_line('调查目标'),
                'recruit_restriction': grab_line('初始招募与干员'),
                'initial_collectible_ids': list(dict.fromkeys(init_cols)),
                'squad_restriction': grab_line('可用分队'),
                'special_environment': grab_line('特殊环境'),
                'rewards': rewards,
            })
    return entries

def parse_impression():
    text = wfile('萨卡兹的无终奇语')
    sec = text.split('\n==印象重建==\n')[1].split('\n==巫仪档案库==\n')[0]
    tables = []
    for tm in re.finditer(r'\{\| class="wikitable[^"]*"[^\n]*\n(.*?)\n\|\}', sec, re.S):
        body = tm.group(1)
        # node title from first row after '!'
        mt = re.search(r'!\s*colspan=3[^|]*\|\s*([^\n]+)', body)
        if not mt: continue
        node = mt.group(1).strip()
        if node not in ('安全的角落', '诡意行商', '去伪存真'):
            continue
        solidify = []
        deepen = []
        mode = None
        for line in body.splitlines():
            if '固化效果' in line: mode = 'solidify'; continue
            if '加深效果' in line: mode = 'deepen'; continue
            if not line.startswith('|'): continue
            if line.startswith('|-') or line.startswith('|}'): continue
            cells = [multiline(x) for x in re.split(r'\s*\|\|\s*|\s*!!\s*', line.lstrip('|'))]
            if mode == 'solidify':
                # § n | effect | cost ; may wrap rows
                if cells and cells[0].startswith('§'):
                    solidify.append({'level': cells[0].strip(), 'effect': cells[1] if len(cells) > 1 else '', 'cost': cells[2] if len(cells) > 2 else ''})
            elif mode == 'deepen':
                md = re.search(r'colspan=2\|(.+)', line)
                mc = re.search(r'rowspan=\d+\|(\d+)', line)
                if md:
                    deepen.append({'effect': multiline(md.group(1)), 'cost': mc.group(1) if mc else ''})
                elif mc:
                    # cost applies to preceding row(s)
                    for dd in deepen:
                        if not dd.get('cost'):
                            dd['cost'] = mc.group(1)
        tables.append({'node': node, 'solidify': solidify, 'deepen': deepen,
                       'raw': multiline(body)})
    return tables

def parse_crafting():
    text = wfile('萨卡兹的无终奇语')
    sec = text.split('==事件节点==')[1].split('\n==结局==')[0]
    # fixed recipes table after "固定产物"
    i0 = sec.find('解读中存在固定产物的配方如下')
    block = sec[i0:] if i0 != -1 else ''
    recipes = []
    cur = []
    for line in block.splitlines():
        if line.startswith('|-'):
            if cur:
                names = re.findall(r'\{\{:萨卡兹的无终奇语/思绪图标\|([^|}]+)', '\n'.join(cur))
                if len(names) >= 3:
                    recipes.append({'inputs': names[:-1], 'output': names[-1], 'output_type': 'thought', 'raw': '\n'.join(cur)})
                else:
                    # collectible link output
                    m = re.search(r'\[\[文件:收藏品 [^|]*\|[^|]*\|([^|]+)\|link=[^\]]*#(\d+)\]\]', '\n'.join(cur))
                    if names and m:
                        recipes.append({'inputs': names, 'output': m.group(1), 'output_id': m.group(2), 'output_type': 'collectible', 'raw': '\n'.join(cur)})
                cur = []
        else:
            cur.append(line)
    # dedupe
    out = []; seen = set()
    for r in recipes:
        k = (tuple(r['inputs']), r['output'])
        if k in seen: continue
        seen.add(k); out.append(r)
    return out

def parse_nodes():
    text = wfile('萨卡兹的无终奇语')
    sec = text.split('\n==事件节点==\n')[1].split('\n==结局==\n')[0]
    # restrict to bullet list at top before probability table
    nodes = []
    cur = None
    for line in sec.splitlines():
        line = line.rstrip()
        m = re.match(r'^\*\s*(.*?)\s*　\s*(\S.*)$', line)
        if m and ('color' in m.group(1) or '#var' in m.group(1)):
            en = clean_extra(m.group(1))
            name = clean_extra(m.group(2))
            cur = {'name': name, 'name_en': en, 'quote': '', 'description': '', 'notes': []}
            nodes.append(cur)
        elif cur is not None and line.startswith(': '):
            val = clean_extra(line[2:])
            if not cur['quote']:
                cur['quote'] = val
            elif not cur['description']:
                cur['description'] = val
            else:
                cur['notes'].append(val)
        elif cur is not None and line.startswith(':') and '解读结果概率' not in line:
            cur['notes'].append(clean_extra(line[1:]))
    for nd in nodes:
        if '　' in nd['name']:
            parts = [x.strip() for x in nd['name'].split('　') if x.strip()]
            if len(parts) >= 2:
                nd['name_en'] = parts[0]
                nd['name'] = parts[-1]
        nd['name_en'] = nd.get('name_en', '').strip()
    return nodes

def parse_initial_state():
    text = wfile('萨卡兹的无终奇语')
    sec = text.split('==开始探索==')[1].split('==区域==')[0]
    m = re.search(r'\{\| class="wikitable is-init-values.*?\n\|\}', sec, re.S)
    if not m: return {}
    t = m.group(0)
    p2 = re.findall(r'\|\s*!?\s*([^\n|]+?)\s*\n\|\s*\{\{color\|[^|]+\|([^}]+)\}\}', t)
    state = {}
    for label, val in p2:
        label = clean_extra(label)
        label = re.sub(r'^.*?\]\]\s*', '', label).strip()
        if '思维负荷' in label: label = '思维负荷临界值'
        elif '构想数量' in label: label = '构想数量'
        elif '目标生命值' in label: label = '目标生命值'
        elif '可携带干员数' in label: label = '可携带干员数'
        elif label.endswith('希望'): label = '希望'
        elif label.endswith('源石锭'): label = '源石锭'
        state[label] = sv(val)
    return state

# ------------------------------------------------------------------
# MAIN
# ------------------------------------------------------------------
def main():
    events, total_options = parse_events()
    collectibles, cat_map = parse_collectibles()
    thoughts = parse_thoughts()
    stages, era_q, count_q = parse_stages()
    squads = parse_squads()
    difficulties = parse_difficulties()
    regions, generic_rogue = parse_regions()
    narrators = parse_narrators()
    deep = parse_deep_exploration()
    impression = parse_impression()
    crafting = parse_crafting()
    nodes = parse_nodes()
    init_state = parse_initial_state()

    # write JSON
    def dump(name, obj):
        (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')
        n = len(obj) if isinstance(obj, (list, dict)) else 1
        print(f'wrote {name}: {n}')

    dump('events.json', events)
    dump('collectibles.json', collectibles)
    dump('thoughts.json', thoughts)
    dump('stages.json', stages)
    dump('squads.json', squads)
    dump('difficulties.json', difficulties)
    dump('regions.json', {'regions': regions, 'rogue_chapter_generic': generic_rogue})
    dump('narrators.json', narrators)
    dump('deep_exploration.json', deep)
    dump('impression.json', impression)
    dump('crafting.json', crafting)
    dump('nodes.json', nodes)
    dump('initial_state.json', init_state)
    dump('quickcheck.json', {'era_thorns': era_q, 'enemy_count': count_q, 'collectible_categories': cat_map})

    print('COUNTS events', len(events), 'options', total_options, 'scenes', sum(e['scene_count'] for e in events))
    print('events types', Counter(e['type'] for e in events))
    print('collectibles', len(collectibles), Counter(c['category'] for c in collectibles))
    print('thoughts', len(thoughts), Counter(t['category'] for t in thoughts))
    print('stages', len(stages), Counter(s['category'] for s in stages), 'missing', sum(1 for s in stages if s.get('missing_source_page')))
    print('squads', len(squads), [s['name'] for s in squads])
    print('difficulties', len(difficulties), [(d.get('level'), d.get('name')) for d in difficulties][:25])
    print('regions', [(r['floor_code'], r['name'], r['node_length'], len(r['endings']), len(r['unlock_steps'])) for r in regions])
    print('narrators', len(narrators), [(n['month'], n['title'], n['operator']) for n in narrators])
    print('deep', len(deep), [(d['chapter'], d['name']) for d in deep])
    print('impression', [(i['node'], len(i['solidify']), len(i['deepen'])) for i in impression])
    print('crafting', len(crafting), [(c['inputs'], c['output']) for c in crafting])
    print('nodes', len(nodes), [n['name'] for n in nodes])
    print('initial_state', init_state)

if __name__ == '__main__':
    main()
