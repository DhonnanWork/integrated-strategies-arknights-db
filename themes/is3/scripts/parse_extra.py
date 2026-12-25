#!/usr/bin/env python3
"""Extra parsers for IS3: symbols, deep exploration, monthly mappings, regions, difficulty, squads, ecology."""
import re, json
from parse_templates import find_templates, parse_template_content, split_top
from parse_is3 import clean_wiki, sv

def section(text, start, end=None, include_start=False):
    i = text.find(start)
    if i < 0:
        raise KeyError(start)
    if not include_start:
        i += len(start)
    if end:
        j = text.find(end, i)
        if j < 0:
            return text[i:]
        return text[i:j]
    return text[i:]

def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s)

# ---------- symbol tables ----------
def parse_symbol_table(txt, kind):
    """Parse rows with [[文件:...]] + <big>name</big> ---- body."""
    rows = []
    # split at table row separator lines
    blocks = re.split(r'\n\|-\s*(?:\n|$)', txt)
    for b in blocks:
        m = re.search(r'<big>(.*?)</big>', b, re.S)
        if not m:
            continue
        img = re.search(r'\[\[(?:文件|File):([^|\]]+)', b)
        name_raw = m.group(1)
        name = sv(name_raw).replace('|}', '').strip()
        after = b[m.end():]
        after = re.sub(r'^\s*----\s*', '', after)
        # remove trailing table closing etc
        # flavor is single-quoted ''...'' (not part of ''')
        flavor = ''
        fm = re.search(r"(?<!')''(?!')([^']+)''(?!')", after)
        if fm:
            flavor = sv(fm.group(1))
            after_wo = after[:fm.start()] + after[fm.end():]
        else:
            after_wo = after
        # split effect lines on <br>
        parts = re.split(r'<br\s*/?>', after_wo)
        lines = []
        for p in parts:
            c = clean_wiki(p)
            for ln in c.split('\n'):
                ln = ln.strip()
                if ln and ln not in ('|}', '|-', '{|') and not ln.startswith('|}'):
                    lines.append(ln)
        effect = lines[0] if lines else ''
        notes = lines[1:] if len(lines) > 1 else []
        image_file = img.group(1).strip() if img else ''
        rows.append({
            'name': name,
            'image': image_file,
            'image_url': '',
            'effect': effect,
            'notes': notes,
            'flavor': flavor,
        })
    return rows

def parse_symbols(record_text, deep_text):
    sym = {}
    # 深蓝记录仪 page
    sec_insp = section(record_text, '===启示===', '===排异反应===')
    sym['inspirations'] = parse_symbol_table(sec_insp, 'inspiration')
    sec_rej = section(record_text, '===排异反应===', '===大群的呼唤===')
    base = section(sec_rej, '====基础排异反应====', '====组合排异反应====')
    combo = section(sec_rej, '====组合排异反应====')
    sym['rejections_base'] = parse_symbol_table(base, 'rejection')
    sym['rejections_combo'] = parse_symbol_table(combo, 'rejection_combo')
    sec_calls = section(record_text, '===大群的呼唤===', '==壳中回响==')
    sym['calls'] = parse_symbol_table(sec_calls, 'call')
    # 深入探索
    sec_plus = section(deep_text, '===启示+===', '===排异反应+===')
    sym['inspirations_plus'] = parse_symbol_table(sec_plus, 'inspiration_plus')
    sec_rp = section(deep_text, '===排异反应+===', '<noinclude>')
    sym['rejections_plus'] = parse_symbol_table(sec_rp, 'rejection_plus')
    # annotate IDs and components
    for key, prefix in [('inspirations','insp_'),('inspirations_plus','insp_plus_'),('rejections_base','rej_'),('rejections_combo','rej_combo_'),('rejections_plus','rej_plus_'),('calls','call_')]:
        for i, r in enumerate(sym[key], 1):
            r['id'] = f'{prefix}{i:02d}'
            # extract number from image if any
            m = re.search(r'(\d+)\.png$', r['image'])
            r['image_index'] = int(m.group(1)) if m else None
    # combo components mapping
    base_names = {r['name']: r['name'] for r in sym['rejections_base']}
    combo_parts = {
        '退行与失调': ['神经退行','专注失调'],
        '退行与障碍': ['神经退行','造血障碍'],
        '退行与畸变': ['神经退行','血肉畸变'],
        '失调与障碍': ['专注失调','造血障碍'],
        '失调与畸变': ['专注失调','血肉畸变'],
        '障碍与畸变': ['造血障碍','血肉畸变'],
    }
    for r in sym['rejections_combo']:
        r['components'] = combo_parts.get(r['name'], [])
    return sym

# ---------- deep exploration ----------
def parse_deep_exploration(text, col_by_id):
    out = []
    set_name = ''
    # split preserving order by headings
    tokens = re.split(r'^(==[^=\n].*?==\s*$|===#[^\n]+===\s*$)', text, flags=re.M)
    cur = None
    for tok in tokens:
        if tok.startswith('==') and not tok.startswith('==='):
            set_name = tok.strip('= \n')
        elif tok.startswith('===#'):
            if cur:
                out.append(cur)
            head = tok.strip('= \n')
            m = re.match(r'#?([\d-]+)\s*(.*)', head)
            cur = {'set': set_name, 'id': m.group(1) if m else '', 'title': m.group(2).strip() if m else head, 'raw': ''}
        elif cur is not None:
            cur['raw'] += tok
    if cur:
        out.append(cur)
    results = []
    for c in out:
        body = c['raw']
        quote_m = re.search(r"''([^']+)''", body)
        quote = sv(quote_m.group(1)) if quote_m else ''
        # initial state values: pairs of label -> value in first table
        stats = {}
        labels = {
            '目标生命值': 'life_points', '希望': 'hope', '源石锭': 'originium',
            '可携带干员数': 'squad_limit', '骰子': 'dice', '钥匙': 'keys'
        }
        for m in re.finditer(r'\|\s*([^|\n]*?)\]\]\s*([^|\n]+?)\n\|\s*(\{\{color\|[^}]+\}\})', body):
            lab = strip_tags(m.group(1)).strip()
            lab = re.sub(r'^.*?(目标生命值|希望|源石锭|可携带干员数|骰子|钥匙)$', r'\1', lab)
            if lab in labels:
                stats[labels[lab]] = sv(m.group(3))
        # simpler explicit replacements for stats not matching above (emojis / mdi)
        for lab, key in labels.items():
            if key not in stats:
                mm = re.search(r'!?[^\n|]*' + re.escape(lab) + r'\s*\n\|\s*(\{\{color\|[^}]+\}\})', body)
                if mm:
                    stats[key] = sv(mm.group(1))
        def field(label):
            mm = re.search(r"'''" + re.escape(label) + r"'''\s*\n\|\s*([^\n]*)", body)
            return mm.group(1).strip() if mm else ''
        target = sv(field('调查目标'))
        recruit_raw = field('初始招募与干员')
        recruit = sv(recruit_raw)
        col_raw = field('初始持有收藏品')
        col_ids = re.findall(r'\{\{收藏品/快捷图标\|(\d+)', col_raw)
        cols = [{'id': cid, 'name': col_by_id.get(cid, {}).get('name', '')} for cid in col_ids]
        squads = sv(field('可用分队'))
        env_raw = field('特殊环境')
        env_raw = re.sub(r'^\s*style\s*=\s*"[^"]*"\s*\|\s*', '', env_raw)
        env_parts = []
        for p in re.split(r'<br\s*/?>', env_raw):
            cl = clean_wiki(p)
            for ln in cl.split('\n'):
                ln = ln.strip()
                if ln:
                    env_parts.append(ln)
        env = '\n'.join(env_parts)
        # rewards
        rewards = []
        rew_block = ''
        rm = re.search(r"colspan\s*=\s*2\|\{\{道具图标", body)
        if rm:
            rew_block = body[rm.start():]
        for s, e, t in find_templates(rew_block):
            if t.startswith('道具图标|'):
                p = split_top(t, '|')
                if len(p) >= 3:
                    rewards.append({'name': p[1].strip(), 'quantity': p[2].strip()})
        results.append({
            'set': c['set'], 'id': c['id'], 'title': c['title'], 'quote': quote,
            'initial_stats': stats, 'target': target, 'recruit': recruit,
            'initial_collectibles': cols, 'squads': squads, 'special_environment': env,
            'rewards': rewards,
        })
    return results

# ---------- monthly mappings ----------
def parse_monthly_mappings(text, record_text, col_by_id):
    # split top-level == sections
    secs = re.split(r'\n==([^=\n][^=\n]*?)==\s*\n', text)
    out = []
    for i in range(1, len(secs), 2):
        title = secs[i].strip()
        body = secs[i+1]
        if not title:
            continue
        quote_m = re.search(r"''([^']+)''", body)
        quote = sv(quote_m.group(1)) if quote_m else ''
        # operator from 映射对象 table big link
        op = ''
        om = re.search(r'<big>.*?\[\[([^\]|]+)(?:\|([^\]]*))?\]\].*?</big>', body, re.S)
        if om:
            op = sv(om.group(2) or om.group(1))
        op_link = om.group(1).strip() if om else ''
        # initial stats
        stats = {}
        stat_sec = section(body, '===初始附加条件===', '====初始收藏品====') if '====初始收藏品====' in body else body
        for lab, key in {'目标生命值':'life_points','希望':'hope','源石锭':'originium','可携带干员数':'squad_limit','骰子':'dice','钥匙':'keys'}.items():
            # cells like | {{color|dodgerblue|4}} after label
            mm = re.search(re.escape(lab) + r'\s*\n\|\s*(\{\{[^}]+\}\})', stat_sec)
            if mm:
                stats[key] = sv(mm.group(1))
        # initial collectible template
        col = None
        for s, e, t in find_templates(body):
            if t.startswith('收藏品|') or t.startswith('收藏品\n'):
                tt = parse_template_content(t)
                n = tt['named']
                if 'ID' in n:
                    col = {
                        'id': sv(n.get('ID','')), 'name': sv(n.get('名称','')), 'iconId': sv(n.get('iconId','')),
                        'rarity': sv(n.get('稀有度','')), 'effect': sv(n.get('效果','')), 'description': sv(n.get('描述','')),
                    }
                    break
        sq_m = re.search(r'\{\{月度小队分队限制\|([^}]*)\}\}', body)
        squads = []
        if sq_m:
            for item in sq_m.group(1).split(';'):
                if ',' in item:
                    sid, sname = item.split(',', 1)
                    squads.append({'id': sid.strip(), 'name': sname.strip()})
        voucher_sec = section(body, '====初始干员招募券====', '===万象追忆录===') if '===万象追忆录===' in body else body
        voucher_m = re.search(r'在以下招募券中随机抽取两张.*?[：:]\s*(.*?)(?:\n==|\Z)', voucher_sec, re.S)
        vouchers = re.findall(r'\{\{:集成战略/快速招募券\|([^}]+)\}\}', body)
        # mission target & rewards
        mission = ''
        mm = re.search(r"position:relative;\|\{\{道具图标", body)
        # from 委托报酬 table: second row cell
        rew_sec = section(body, '===委托报酬===', '\n==') if '===委托报酬===' in body else ''
        mt = re.search(r"\|\|\s*\|\s*style=\"color:#FFB425; font-size:12pt\"\|'''任务'''\s*\n\|\s*([^\n]+)", rew_sec)
        if not mt:
            mt = re.search(r"'''任务'''\s*\n\|\s*([^\n]+)", rew_sec)
        if mt:
            mission = sv(mt.group(1))
        rewards = []
        for s, e, t in find_templates(rew_sec):
            if t.startswith('道具图标|'):
                p = split_top(t, '|')
                if len(p) >= 3:
                    rewards.append({'name': p[1].strip(), 'quantity': p[2].strip()})
        # memory text from 深蓝记录仪 section with same title
        memory_parts = []
        try:
            rsec = section(record_text, '===' + title + '===', '\n===', include_start=False)
            rsec = re.split(r'\n===?[^=]', rsec)[0]
            for pm in re.finditer(r"\|\s*'''Part\.(\d+)'''\s*<small>(.*?)</small>[^\n]*\n\|-[^\n]*\n\|[^\n]*?''(.*?)''\n\|-[^\n]*\n\|[^\n]*?<poem>(.*?)</poem>", rsec, re.S):
                memory_parts.append({
                    'part': int(pm.group(1)),
                    'unlock_condition': sv(pm.group(2)),
                    'quote': sv(pm.group(3)),
                    'text': sv(pm.group(4)),
                })
            if memory_parts:
                memory = '\n\n'.join(f"Part.{p['part']:02d}（{p['unlock_condition']}）\n{p['quote']}\n{p['text']}" for p in memory_parts)
            else:
                memory = clean_wiki(rsec)
                memory = re.sub(r'\n?(\{\|[^\n]*|\|\}|\|-|!.*)', '', memory)
        except Exception:
            memory = ''
        out.append({
            'title': title, 'quote': quote, 'operator': op, 'operator_link': op_link,
            'initial_stats': stats, 'initial_collectible': col, 'squads': squads,
            'vouchers': vouchers, 'mission': mission, 'rewards': rewards,
            'memory_parts': memory_parts, 'memory_record': memory,
        })
    return out

# ---------- regions ----------
def parse_regions(text):
    sec = section(text, '==区域==', '\n==生态谱系==')
    parts = re.split(r'\{\{AKCollapse/title\|', sec)
    regions = []
    for p in parts[1:]:
        title_raw = p.split('}}', 1)[0]
        if not any(k in title_raw for k in ['海岸','孤岛','略地','温床','岩洞','丛林','摇篮']):
            continue
        body = p.split('}}', 1)[1]
        m = re.search(r'\[\[文件:集成战略_3_层级_([^\|]+)\.png[^\]]*\]\]\s*(.*)', title_raw)
        floor_raw = m.group(1) if m else ''
        title = sv(re.sub(r'\[\[文件:[^\]]*\]\]\s*', '', title_raw).split('|css=')[0])
        center = re.search(r'<div style="text-align: center;">\s*(.*?)\s*</div>', body, re.S)
        ctext = center.group(1) if center else ''
        qm = re.search(r"''([^']+)''", ctext)
        desc = sv(qm.group(1)) if qm else ''
        layout_m = re.search(r'基础节点长度：\s*(\d+)\s*最大分支数：\s*(\d+)(?:<br\s*/?>)?节点排布：(?:<br\s*/?>)?(.*)', ctext)
        node_len = int(layout_m.group(1)) if layout_m else None
        branches = int(layout_m.group(2)) if layout_m else None
        layout = sv(layout_m.group(3)) if layout_m else ''
        lose = re.search(r'\{\{ISArea/end\|class=lose(.*?)\n\}\}', body, re.S)
        lose_text = ''
        if lose:
            lq = re.findall(r"''([^']+)''", lose.group(1))
            lose_text = sv(lq[-1]) if lq else ''
        route = ''
        if "'''进入方式'''" in body:
            rt = body.split("'''进入方式'''", 1)[1]
            cut = rt.find('</div>')
            if cut > 0:
                rt = rt[:cut]
            rt = re.split(r'<!--+\s*ED', rt)[0]
            rt = re.sub(r'<!--.*?-->', '', rt, flags=re.S)
            route = clean_wiki(rt)
            route = re.sub(r'\n{2,}', '\n', route).strip()
        floor_num = {'1':'I','2':'II','3':'III','4':'IV','5':'V','6':'VI'}.get(floor_raw, '未知' if floor_raw=='未知' else '')
        ending_refs = re.findall(r'\{\{ISArea/end\|class=(end\d)', body)
        regions.append({
            'name': title, 'floor': floor_num, 'floor_raw': floor_raw,
            'description': desc, 'node_length': node_len, 'max_branches': branches,
            'node_layout': layout, 'lose_text': lose_text,
            'ending_refs': ending_refs, 'entry_route': route,
            'is_hidden': floor_raw in ('未知',) or title in ('幽海丛林','绀碧摇篮'),
        })
    return regions

# ---------- difficulty ----------
def _split_inline_cells(body, sep):
    cells = []
    buf = []
    i = 0
    dc = ds = 0
    n = len(body)
    while i < n:
        if body.startswith('{{', i):
            dc += 1; buf.append('{{'); i += 2; continue
        if body.startswith('}}', i):
            dc = max(0, dc-1); buf.append('}}'); i += 2; continue
        if body.startswith('[[', i):
            ds += 1; buf.append('[['); i += 2; continue
        if body.startswith(']]', i):
            ds = max(0, ds-1); buf.append(']]'); i += 2; continue
        if dc == 0 and ds == 0 and body.startswith(sep, i):
            cells.append(''.join(buf)); buf = []; i += len(sep); continue
        buf.append(body[i]); i += 1
    cells.append(''.join(buf))
    return cells

def split_table_row(chunk):
    """Split a wikitable row chunk into cell strings, handling inline || / !! separators."""
    cells = []
    for line in chunk.splitlines():
        s = line.strip()
        if not s or s.startswith('|-') or s.startswith('|}'):
            continue
        if s[0] not in '|!':
            if cells:
                cells[-1] += '\n' + s
            continue
        marker = s[0]
        body = s[1:]
        while True:
            m = re.match(r'\s*(?:style|colspan|rowspan|width|class|align|scope|bgcolor)\s*=\s*(?:"[^"]*"|\S+)\s*\|', body, re.I)
            if not m:
                break
            body = body[m.end():]
        sep = '||' if marker == '|' else '!!'
        parts = _split_inline_cells(body, sep)
        cells.extend(parts)
    return cells

def parse_difficulty(text):
    sec = section(text, '=== 常规行动 ===', '选择难度并开始后')
    # take the first wikitable after '进阶式扩展难度'
    start = sec.find('{| class="wikitable" style="text-align:center;"')
    tbl = sec[start:]
    tbl = tbl[:tbl.find('\n|}')]
    rows = re.split(r'\n\|-\s*(?:style="[^"]*"\s*)?\n', tbl)
    out = []
    for r in rows:
        if '浪静风平' in r or '波涛迭起' in r:
            cells = split_table_row(r)
            # clean cells
            cc = [sv(c) for c in cells]
            # find cell containing difficulty name
            idx = None
            for i, c in enumerate(cc):
                if '浪静风平' in c or '波涛迭起' in c:
                    idx = i; break
            if idx is None:
                continue
            diff_cell = cc[idx]
            lines = [x.strip() for x in diff_cell.split('\n') if x.strip()]
            name = lines[0] if lines else ''
            subtitle = lines[1] if len(lines) > 1 else ''
            name = name.replace('波涛迭起·0','波涛迭起').replace('（标准）','')
            rest = cc[idx+1:]
            out.append({
                'name': name, 'subtitle': subtitle,
                'level': rest[0] if len(rest) > 0 else '',
                'condition': rest[1] if len(rest) > 1 else '',
                'enemy_difficulty': rest[2] if len(rest) > 2 else '',
                'score_multiplier': rest[3] if len(rest) > 3 else '',
            })
    return out

# ---------- squads ----------
def parse_squads(text):
    sec = section(text, "'''1. 选择分队'''", "'''2. 选择行动奖励'''")
    start = sec.find('{| class="wikitable"')
    tbl = sec[start:]
    tbl = tbl[:tbl.find('\n|}')]
    rows = re.split(r'\n\|-\s*\n', tbl)
    out = []
    for r in rows:
        if '分队' not in r or '[[' not in r:
            continue
        cells = split_table_row(r)
        if len(cells) < 3:
            continue
        left, eff, unlock = cells[0], cells[1], cells[2]
        img = re.search(r'\[\[文件:([^|\]]+)', left)
        nm = re.findall(r'分队', left)
        # name is last line after <br>
        lines = [x.strip() for x in re.sub(r'\[\[文件:[^\]]*\]\]', '', left).split('<br>')]
        name = ''
        for ln in reversed(lines):
            ln = sv(ln)
            if ln:
                name = ln; break
        name = name.replace('NEW', '').strip()
        out.append({
            'name': name, 'image': img.group(1) if img else '',
            'effect': sv(eff), 'unlock': sv(unlock),
        })
    return out

# ---------- ecology rewards ----------
def parse_ecology(text):
    sec = section(text, '==生态谱系==', '\n==认知塑造==')
    out = []
    for s, e, t in find_templates(sec):
        if t.startswith('活动里程碑2|'):
            p = split_top(t, '|')
            if len(p) >= 5:
                exp = p[1].split('=',1)[1].strip() if '=' in p[1] else ''
                out.append({'level': int(p[2].strip()) if p[2].strip().isdigit() else p[2].strip(),
                            'exp_per_level': exp, 'item': p[3].strip(), 'quantity': p[4].strip()})
    return out
