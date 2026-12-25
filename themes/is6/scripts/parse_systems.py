import re, json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from wiki_utils import *
from parse_suishi import parse_presences
ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT/'raw/pages'

def parse_regions():
    main = (PAGES/'岁的界园志异.wiki').read_text(encoding='utf-8')
    reg = main[main.find('==区域=='):main.find('==事件节点==')]
    titles = list(re.finditer(r'\{\{AKCollapse/title\|\[\[文件:集成战略_6_层级_(\d+)\.png[^\]]*\]\]\s*([^|}\n]+)', reg))
    out = []
    for i, m in enumerate(titles):
        nxt = titles[i+1].start() if i+1 < len(titles) else len(reg)
        block = reg[m.end():nxt]
        block = block.split('}}', 1)[1] if '}}' in block else block
        # cut off ending subroutes
        ce = block.find('{{ISArea/end|class=lose')
        intro = block[:ce] if ce != -1 else block
        cleaned = clean_wiki(intro, keep_popup=True)
        lev = m.group(1); name = sv(m.group(2))
        def grab(pat):
            mm = re.search(pat, cleaned)
            return sv(mm.group(1)) if mm else ''
        quote = ''
        mq = re.search(r"''([^'\n]+)''", intro)
        if mq: quote = sv(mq.group(1))
        metrics = grab(r'(高度.*?倍)')
        node_range = grab(r'节点范围：([^\n]+?)(?:\s+节点总数|$)')
        node_count = grab(r'节点总数：([^\n（]+?)(?:（|$)')
        node_len = grab(r'(?:基础)?节点长度：([^\n]+?)\s+最大分支数')
        branches = grab(r'最大分支数：(\d+)')
        layout = ''
        ml = re.search(r'节点排布：\s*(.*?)(?:\n\n|\Z)', cleaned, re.S)
        if ml: layout = ml.group(1).strip()
        rtype = '岁兽残识' if lev == '0' else ('隐藏区域' if lev in ('6','12','1102') else '常规区域')
        # remove header lines from mechanics text
        mech_lines = [l for l in cleaned.splitlines() if not any(k in l for k in ('节点范围：', '节点总数：', '节点长度：', '节点排布：'))]
        mech = '\n'.join(mech_lines).strip()
        out.append({'name': name, 'level_id': int(lev) if lev.isdigit() else lev,
                    'type': rtype, 'quote': quote, 'metrics': metrics,
                    'node_range': node_range, 'node_count': node_count,
                    'node_length': node_len, 'max_branches': branches,
                    'layout': layout, 'mechanics': mech,
                    'prts_url': 'https://prts.wiki/w/岁的界园志异#区域'})
    return out

def parse_squads():
    main = (PAGES/'岁的界园志异.wiki').read_text(encoding='utf-8')
    sec = main[main.find("'''1. 选择分队'''"):main.find('**2. 选择') if main.find('**2. 选择') != -1 else main.find('===', main.find("'''1. 选择分队'''")+10)]
    start = sec.find('{| class="wikitable"')
    end = sec.find('\n|}', start)
    table = sec[start:end]
    rows = table.split('\n|-')
    squads = []
    for row in rows:
        m = re.search(r'集成战略 分队 (\d+)\.png[^\]]*\]\](.*)', row)
        if not m: continue
        sid = int(m.group(1))
        first_line = row.splitlines()[0]
        # squad name from first line
        nm_part = clean_wiki(first_line)
        nm_part = nm_part.replace('新 ', '').strip()
        name = nm_part if nm_part.endswith('分队') else (m.group(2) or '')
        name = sv(re.sub(r'^.*?分队\s*\d+\.png[^\]]*\]\]', '', name)) or sv(nm_part)
        # cells: split row lines
        lines = row.splitlines()
        # effect starts at line beginning with | after name line (usually second line)
        name_idx = next((i for i,l in enumerate(lines) if '分队' in l and '.png' in l), 0)
        tong_idx = None
        for i,l in enumerate(lines):
            if i > name_idx and l.startswith('|') and ('通宝图标' in l or 'display:flex' in l):
                tong_idx = i; break
        if tong_idx is None:
            # no tongbao? look for next cell
            tong_idx = name_idx + 2 if len(lines) > name_idx + 2 else len(lines)
        effect_raw = '\n'.join(lines[name_idx+1:tong_idx])
        effect_raw = re.sub(r'^\s*\|', '', effect_raw, count=1)
        effect = sv(effect_raw, keep_popup=True)
        # unlock is last line starting with | not part of tongbao/popups
        unlock = ''
        for l in reversed(lines):
            ls = l.strip()
            if ls.startswith('|') and not any(k in ls for k in ('通宝','popup','钱盒','通宝1','通宝2','}})','display:flex','img','span')):
                unlock = sv(ls[1:]); break
        tong_raw = '\n'.join(lines[tong_idx:]) if tong_idx < len(lines) else ''
        tong = []
        seen = set()
        for tm in re.finditer(r'通宝图标\|([^|}\n]+)\|([^|}\n]+)\|([^|}\n]+)', tong_raw):
            key = (tm.group(1), tm.group(2), tm.group(3))
            if key not in seen:
                seen.add(key); tong.append({'id': tm.group(1), 'name': tm.group(2), 'type': tm.group(3)})
        if not tong:
            for tm in re.finditer(r'通宝1名称=([^|}\n]+)\|通宝1图标=([^|}\n]+)\|通宝1币制=([^|}\n]+)', tong_raw):
                key = (tm.group(2), tm.group(1), tm.group(3))
                if key not in seen:
                    seen.add(key); tong.append({'id': tm.group(2), 'name': tm.group(1), 'type': tm.group(3)})
        if not tong:
            for tm in re.finditer(r'通宝\d+名称=([^|}\n]+)\|通宝\d+图标=([^|}\n]+)\|通宝\d+币制=([^|}\n]+)', tong_raw):
                key = (tm.group(2), tm.group(1), tm.group(3))
                if key not in seen:
                    seen.add(key); tong.append({'id': tm.group(2), 'name': tm.group(1), 'type': tm.group(3)})
        squads.append({'id': sid, 'name': name, 'effect': effect, 'tongbao': tong, 'unlock': unlock,
                       'icon': f'集成战略 分队 {sid}.png'})
    return squads

def _strip_heading_sections(raw):
    return raw

def parse_deep_exploration():
    text = (PAGES/'岁的界园志异__深入探索.wiki').read_text(encoding='utf-8')
    # remove comments/styles for parsing; preserve original for regex
    cats = [(m.start(), m.group(1).strip()) for m in re.finditer(r'^==([^=\n]+)==\s*$', text, re.M)]
    entries = []
    heads = list(re.finditer(r'^===#([0-9\-]+)\s*([^=\n]+)===\s*$', text, re.M))
    for i, m in enumerate(heads):
        st = m.start(); en = heads[i+1].start() if i+1 < len(heads) else len(text)
        # stop at next category header
        ncat = next((p for p, _ in cats if p > st), len(text))
        en = min(en, ncat)
        sec = text[st:en]
        cat = ''
        for p, c in cats:
            if p < st: cat = c
        unlock = sv(sec.split('===', 1)[0])
        # unlock line is after heading before quote
        quote_m = re.search(r"''([^'\n]+)''", sec)
        quote = sv(quote_m.group(1)) if quote_m else ''
        img_m = re.search(r'\[\[文件:([^|\]]+深入探索条目[^|\]]+)', sec)
        img = img_m.group(1) if img_m else ''
        # stats: rows after 目标生命值 etc
        def stat(label):
            mm = re.search(re.escape(label) + r'.*?\n\|\s*\{\{color\|[^|]+\|([^}]+)\}\}', sec, re.S)
            return sv(mm.group(1)) if mm else ''
        stats = {'life': stat('目标生命值'), 'hope': stat('希望'), 'silver': stat('源石锭'),
                 'operators': stat('可携带干员数'), 'tickets_retain': stat('招募券留存'), 'tickets': stat('票券'),
                 'shield': stat('护盾'), 'candles': stat('烛火')}
        # initial coins before 分队提供
        coins_raw = sec.split('分队通宝=yes')[0] if '分队通宝=yes' in sec else sec
        coins = []
        seen = set()
        for cm in re.finditer(r'通宝图标\|(?:link=[^|]+\|)?(rogue_5_copper_[A-Z0-9_]+)\|([^|}\n]+)\|([^|}\n]+)(?:\|数量=([^|}\n]+))?', sec):
            cid, name, typ, qty = cm.group(1), cm.group(2), cm.group(3), cm.group(4)
            if (cid, name, typ, qty) in seen: continue
            if len(coins) >= 40: break
            # only within initial coin part (before 调查条件 table)
            if cm.start() > sec.find("'''调查条件'''"): break
            seen.add((cid, name, typ, qty)); coins.append({'id': cid, 'name': name, 'type': typ, 'count': sv(qty) if qty else '1'})
        # key-value rows: line containing '''LABEL''' then next line value
        def kv_raw(label):
            lines = sec.splitlines()
            for j, l in enumerate(lines):
                if f"'''{label}'''" in l:
                    for k in range(j+1, min(j+4, len(lines))):
                        if lines[k].strip() and not lines[k].strip().startswith('|-'):
                            v = lines[k].strip()
                            v = v[1:] if v.startswith('|') else v
                            v = re.sub(r'^\s*style="[^"]*"\s*\|\s*', '', v)
                            return v
            return ''
        def kv(label):
            return sv(kv_raw(label), keep_popup=True)
        goal = kv('调查目标')
        recruit = kv('初始招募与干员')
        ic_raw = kv_raw('初始持有收藏品')
        initial_collectibles = sv(ic_raw, keep_popup=True)
        ic_list = []
        for im in re.finditer(r'收藏品/快捷图标\|(\d+)\|([^|}\n]*)', ic_raw):
            ic_list.append({'id': im.group(1).zfill(3), 'name': '', 'source_page': im.group(2).strip()})
        if not ic_list and ic_raw and initial_collectibles:
            ic_list = [{'id': '', 'name': initial_collectibles}]
        squads_avail = kv('可用分队')
        special = kv('特殊环境')
        rewards = []
        for rm in re.finditer(r'道具图标\|([^|}\n]+)\|([^|}\n]+)', sec):
            if rm.group(1) not in [r['name'] for r in rewards]:
                rewards.append({'name': rm.group(1), 'qty': rm.group(2)})
        entries.append({
            'id': '#' + m.group(1), 'title': sv(m.group(2)), 'category': cat, 'unlock': unlock,
            'quote': quote, 'image': img, 'initial_stats': stats, 'initial_coins': coins,
            'goal': goal, 'initial_recruit': recruit, 'initial_collectibles': initial_collectibles,
            'initial_collectibles_list': ic_list,
            'available_squads': squads_avail, 'special_environment': special, 'rewards': rewards,
            'prts_url': 'https://prts.wiki/w/岁的界园志异/深入探索#' + m.group(1) + '_' + sv(m.group(2)),
        })
    # categories with unlock conditions
    cat_list = []
    for i, (p, c) in enumerate(cats):
        block = text[p:cats[i+1][0] if i+1 < len(cats) else len(text)]
        lines = [l for l in block.splitlines() if l.strip()]
        unlock = sv(lines[1]) if len(lines) > 1 else ''
        cat_list.append({'name': c, 'unlock': unlock})
    return {'entries': entries, 'categories': cat_list, 'count': len(entries)}

def _story_parts(sec):
    parts = []
    for pm in re.finditer(r"'''PART\s*(\d+)'''\s*<small>(.*?)</small>.*?(?:<span[^>]*>(.*?)</span>|\|\s*''(.*?)'').*?<poem>(.*?)</poem>", sec, re.S):
        title = pm.group(3) if pm.group(3) is not None else pm.group(4)
        parts.append({'part': int(pm.group(1)), 'unlock_condition': sv(pm.group(2)), 'title': sv(title), 'text': sv(pm.group(5))})
    return parts

def parse_visitors():
    text = (PAGES/'岁的界园志异__游览者列表.wiki').read_text(encoding='utf-8')
    tuji = (PAGES/'岁的界园志异__见字图册.wiki').read_text(encoding='utf-8')
    interview_sec = extract_section(tuji, '游园访谈')
    interviews = {}
    heads = list(re.finditer(r'^===([^=\n]+)===\s*$', interview_sec, re.M))
    for i, m in enumerate(heads):
        sec = interview_sec[m.end():heads[i+1].start() if i+1 < len(heads) else len(interview_sec)]
        opm = re.search(r'界园游客：\[\[([^\]|]+)', sec)
        interviews[m.group(1).strip()] = {'operator': opm.group(1) if opm else '', 'parts': _story_parts(sec), 'raw_text': sv(sec)}
    months = list(re.finditer(r'^==([^=\n]+)==\s*$', text, re.M))
    out = []
    for i, m in enumerate(months):
        month = m.group(1).strip()
        if not re.match(r'20\d\d年', month): continue
        sec = text[m.end():months[i+1].start() if i+1 < len(months) else len(text)]
        quote_m = re.search(r"''([^'\n]+)''", sec)
        quote = sv(quote_m.group(1)) if quote_m else ''
        opm = re.search(r'<big>\'\'\'\[\[([^\]|]+)', sec) or re.search(r'界园游客：\[\[([^\]|]+)', sec)
        op = opm.group(1) if opm else interviews.get(month, {}).get('operator', '')
        # initial stats table lines
        stats = {}
        tv = re.search(r'===初始附加条件===(.*?)(?====初始收藏品====|\Z)', sec, re.S)
        tv_text = tv.group(1) if tv else ''
        for label, key in [('目标生命值','life'),('希望','hope'),('源石锭','silver'),('可携带干员数','operators'),('招募券留存','tickets_retain'),('票券','tickets'),('护盾','shield'),('烛火','candles'),('钱盒容量','coin_box_capacity')]:
            mm = re.search(re.escape(label) + r'.*?\n\|(.*?)(?=\n!|\n\||\Z)', tv_text, re.S)
            if mm:
                val = sv(mm.group(1), keep_popup=True)
                if val: stats[key] = val
        # initial collectibles in section
        col_sec = re.search(r'====初始收藏品====(.*?)(?====分队限制====|\Z)', sec, re.S)
        cols = []
        if col_sec:
            for cm in re.finditer(r'\{\{收藏品\n(.*?)\n\}\}', col_sec.group(1), re.S):
                n = parse_template_content('收藏品\n' + cm.group(1))['named']
                cols.append({'id': sv(n.get('ID','')), 'name': sv(n.get('名称','')), 'rarity': sv(n.get('稀有度','')), 'effect': sv(n.get('效果',''))})
        squad_sec = re.search(r'====分队限制====(.*?)(?====初始干员招募券====|\Z)', sec, re.S)
        squad_raw = squad_sec.group(1) if squad_sec else ''
        squad_text = sv(squad_raw) if squad_raw else ''
        squad_list = []
        msl = re.search(r'月度小队分队限制\|([^}\n]+)', squad_raw)
        if msl:
            for part in msl.group(1).split(';'):
                if ',' in part:
                    iid, nm = part.split(',', 1)
                    squad_list.append({'id': iid.strip(), 'name': nm.strip()})
        recruits = []
        rec_sec = re.search(r'====初始干员招募券====(.*?)(?====游园访谈====|\Z)', sec, re.S)
        if rec_sec:
            # group by row line with 快速招募券
            for line in rec_sec.group(1).splitlines():
                if '快速招募券' in line:
                    group = [sv(x) for x in re.findall(r'快速招募券\|([^}]+)', line)]
                    if group: recruits.append(group)
        reward_sec = re.search(r'===委托报酬===(.*)', sec, re.S)
        tasks = []; rewards = []
        if reward_sec:
            for tm in re.finditer(r"'''任务'''\s*\n\|\s*(.*?)\n", reward_sec.group(1)):
                tasks.append(sv(tm.group(1)))
            for rm in re.finditer(r'道具图标\|([^|}\n]+)\|([^|}\n]+)', reward_sec.group(1)):
                if rm.group(1) not in [r['name'] for r in rewards]: rewards.append({'name': rm.group(1), 'qty': rm.group(2)})
        out.append({
            'month': month, 'operator': op, 'quote': quote,
            'initial_stats': stats, 'initial_collectibles': cols,
            'squad_restriction': squad_text, 'squad_list': squad_list, 'initial_recruit_tickets': recruits,
            'tasks': tasks, 'rewards': rewards,
            'transcript': interviews.get(month, {}).get('parts', []),
            'prts_url': 'https://prts.wiki/w/岁的界园志异/游览者列表#' + month.replace(' ', '_'),
        })
    return {'visitors': out, 'count': len(out)}

def parse_merchant_dialogue(filename):
    text = (PAGES/filename).read_text(encoding='utf-8')
    # split by rowspan category headers
    marks = list(re.finditer(r'!\s*rowspan=\d+[^\n]*?\|\s*([^|\n]+)', text))
    out = []
    for i, m in enumerate(marks):
        cat = sv(m.group(1))
        if not cat or 'width' in cat or len(cat) > 60 or cat.startswith('{{'): continue
        sec = text[m.end():marks[i+1].start() if i+1 < len(marks) else len(text)]
        lines = []
        for pm in re.finditer(r'<p[^>]*>(.*?)</p>', sec, re.S):
            t = sv(pm.group(1))
            if t and t not in lines: lines.append(t)
        if lines: out.append({'category': cat, 'lines': lines})
    return out

def parse_quickcheck():
    if (ROOT/'data/json/stages.json').exists():
        stages = json.loads((ROOT/'data/json/stages.json').read_text(encoding='utf-8'))
    else:
        from parse_stages import parse_all_stages
        stages, _, _ = parse_all_stages()
    names = {s['name']: s['title'] for s in stages}
    def parse_chunk(chunk):
        res = {}
        for line in chunk.splitlines():
            if '：' not in line: continue
            for cell in split_top(line, '|'):
                c = cell.strip()
                if '：' not in c: continue
                c2 = sv(c)
                if '：' not in c2: continue
                nm, val = c2.split('：', 1)
                nm = re.sub(r'\[[IⅠⅡⅢ]+\]', '', nm).strip()
                val = val.strip()
                if nm in names and val:
                    res[names[nm]] = val
        return res
    qt = (PAGES/'岁的界园志异__关卡敌人数量速查.wiki').read_text(encoding='utf-8')
    i1 = qt.rfind('is6-enemy-toggle-extra')
    # first header line starts with 显示; second table begins at line containing is6-enemy-toggle-extra
    line2 = qt.rfind('\n', 0, i1)
    base_chunk = qt[:line2]
    extra_chunk = qt[line2:]
    base = parse_chunk(base_chunk)
    extra = parse_chunk(extra_chunk)
    dc = parse_chunk((PAGES/'岁的界园志异__雕伥速查.wiki').read_text(encoding='utf-8'))
    return {'enemy_count_base': base, 'enemy_count_with_extra18': extra,
            'diaochang_count': dc,
            'notes': {'enemy_count': '基础敌人数量，不含随机刷新的鸭爵/高普尼克/流泪小子/圆仔；仅覆盖速查表列出的关卡。',
                      'enemy_count_with_extra18': '开启<请君入园·18>额外敌人时的敌人数量。',
                      'diaochang': '格式为 普通/紧急 的雕伥数量。'}}

def parse_nodes():
    text = (PAGES/'岁的界园志异.wiki').read_text(encoding='utf-8')
    sec = text[text.find('==事件节点=='):text.find('==结局==')]
    # split regions by known collapse titles
    parts = []
    ms = [m.start() for m in re.finditer(r'\{\{AKCollapse/title\|', sec)]
    markers = [(p, sec[p:p+300]) for p in ms]
    def region_name(title):
        t = clean_wiki(title)
        if '明烛试炼' in t: return '明烛试炼流程'
        if '狭路相逢' in t and '流程' in t: return '狭路相逢流程'
        if '界园' in t and '岁兽' not in t: return '界园'
        if '是非境' in t: return '岁兽残识（是非境）'
        if '今昔境' in t: return '岁兽残识（今昔境）'
        return t[:20]
    node_lists = {}
    for i, m in enumerate(markers):
        end = markers[i+1][0] if i+1 < len(markers) else len(sec)
        # skip the entire title line
        nl = sec.find('\n', m[0])
        block = sec[nl+1:end] if nl != -1 and nl < end else ''
        first_line = m[1].split('\n', 1)[0]
        title_raw = first_line[len('{{AKCollapse/title|'):]
        if title_raw.endswith('}}'): title_raw = title_raw[:-2]
        rn = region_name(title_raw)
        if rn not in ('界园', '岁兽残识（是非境）', '岁兽残识（今昔境）'):
            continue
        nodes = []
        lines = block.splitlines()
        cur = None
        for line in lines:
            is_node = line.startswith('* <span') or (line.startswith('* ') and ('{{#var:newbadge}}' in line or '<span class="chn">' in line))
            if is_node:
                if cur: nodes.append(cur)
                raw_title = line[2:]
                chn_m = re.search(r'<span[^>]*>(.*?)</span>', raw_title)
                chn = sv(chn_m.group(1)) if chn_m else ''
                rest = raw_title[chn_m.end():] if chn_m else raw_title
                rest = re.sub(r'<[^>]+>', '', rest)
                rest_clean = sv(rest)
                count_label = ''
                if chn and (not rest_clean or rest_clean in ('拾贰','柒','壹','贰')):
                    nm = chn; count_label = rest_clean
                else:
                    nm = rest_clean or chn
                cur = {'name': nm, 'chn_label': chn, 'count_label': count_label, 'raw_title': sv(raw_title), 'lines': []}
            elif cur is not None:
                if line.startswith('{{AKCollapse') or line.startswith('|}'):
                    continue
                t = sv(line, keep_popup=True)
                t = re.sub(r'^[*:]+\s*', '', t).strip()
                if t and t not in ('返回',):
                    cur['lines'].append(t)
        if cur: nodes.append(cur)
        node_lists[rn] = nodes
    # add short metadata for 今昔境 modifications manually extracted from raw text
    return node_lists

def parse_knowledge():
    text = (PAGES/'岁的界园志异.wiki').read_text(encoding='utf-8')
    sec = text[text.find('==古今学识=='):text.find('==见字图册==')]
    stages = []
    for m in re.finditer(r'^(阶段·[^=\n]+)=\s*$', sec, re.M):
        st = m.end(); en = sec.find('\n|-', st)
        # next tabber stage or section end
        nxt = re.search(r'^阶段·[^=\n]+=\s*$', sec[st:], re.M)
        block = sec[st:st+nxt.start()] if nxt else sec[st:]
        cleaned = clean_wiki(block, keep_popup=True)
        books = sorted(set(re.findall(r'《([^》]+)》', cleaned)))
        plain_lines = []
        for l in cleaned.splitlines():
            ls = l.strip()
            if not ls or ls.startswith(('{|', '|}', '|-', '</tabber>')): continue
            ls = re.sub(r'^[|!]', '', ls)
            ls = re.sub(r'^(?:rowspan=\d+\s+)?(?:colspan=\d+\s+)?style="[^"]*"\s*\|\s*', '', ls)
            ls = re.sub(r'^(?:rowspan=\d+\s+)?(?:colspan=\d+\s+)?\|\s*', '', ls)
            if ls.strip(): plain_lines.append(ls.strip())
        stages.append({'name': m.group(1), 'books': books, 'text': '\n'.join(plain_lines), 'raw_text': cleaned})
    blocks = sorted(set(re.findall(r'《([^》]+)》', clean_wiki(sec, keep_popup=True))))
    return {'stages': stages, 'all_books': blocks, 'count_books': len(blocks), 'overview': clean_wiki(sec.split('<tabber>')[0], keep_popup=True)}

if __name__ == '__main__':
    for name, fn in [('regions', parse_regions), ('squads', parse_squads), ('deep', parse_deep_exploration), ('visitors', parse_visitors), ('nodes', parse_nodes), ('knowledge', parse_knowledge)]:
        d = fn()
        if isinstance(d, list):
            print('==', name, len(d)); print(json.dumps(d[:2], ensure_ascii=False, indent=1)[:2200])
        elif isinstance(d, dict) and 'entries' in d:
            print('==', name, d['count'], d['categories']); print(json.dumps(d['entries'][0], ensure_ascii=False, indent=1)[:2200])
        elif isinstance(d, dict) and 'visitors' in d:
            print('==', name, d['count']); print(json.dumps(d['visitors'][0], ensure_ascii=False, indent=1)[:2000])
        else:
            print('==', name); print(json.dumps(d, ensure_ascii=False, indent=1)[:2500])
