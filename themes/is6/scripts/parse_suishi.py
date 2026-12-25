import re, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from wiki_utils import *
ROOT = pathlib.Path(__file__).resolve().parent.parent

def parse_presences():
    tuji = (ROOT/'raw/pages/岁的界园志异__见字图册.wiki').read_text(encoding='utf-8')
    sec = extract_section(tuji, '秉烛岁谱')
    lines = sec.splitlines()
    items = []
    cur = None; pending_level = None; last_level_effect = ''; sealed = False
    for i, line in enumerate(lines):
        if '司岁台记录封缄' in line:
            sealed = True
            continue
        m = re.search(r'集成战略 6 岁时 ([^.]+)\.png', line)
        if m:
            sealed = False
            cur = {'name': '', 'iconId': m.group(1), 'motto': '', 'levels': {}, 'awakened_effect': '', 'awakened_quote': '', 'awakened_name': '', 'notes': [], 'prts_url': 'https://prts.wiki/w/岁的界园志异/见字图册#秉烛岁谱'}
            # title/motto next line
            nxt = lines[i+1] if i+1 < len(lines) else ''
            mt = re.search(r"'''(.*?)'''", nxt)
            cur['name'] = sv(mt.group(1)) if mt else m.group(1)
            mm = re.search(r"<br>''(.*?)''", nxt)
            cur['motto'] = sv(mm.group(1)) if mm else ''
            items.append(cur); pending_level = None; last_level_effect = ''
            continue
        if cur is None or sealed: continue
        ml = re.search(r'levelname">(朦胧|真切|入髓)</span>', line)
        if ml:
            pending_level = ml.group(1)
            nxt = lines[i+1] if i+1 < len(lines) else ''
            if nxt.strip() and not nxt.startswith('|-') and 'levelname' not in nxt and not nxt.startswith('|class=') and not nxt.startswith('|colspan'):
                eff = nxt[1:] if nxt.startswith('|') else nxt
                last_level_effect = sv(re.sub(r'^rowspan=\d+\|', '', eff), keep_popup=True)
            cur['levels'][pending_level] = last_level_effect
            continue
        if 'levelname">醒觉' in line:
            nxt = lines[i+1] if i+1 < len(lines) else ''
            if nxt.strip() and not nxt.startswith('|-') and 'levelname' not in nxt:
                eff = nxt[1:] if nxt.startswith('|') else nxt
                small = re.search(r"<span class=\"small\">''(.*?)''</span>", eff, re.S)
                cur['awakened_quote'] = sv(small.group(1)) if small else ''
                cur['awakened_effect'] = sv(re.sub(r'<br>\s*<span class="small">.*?</span>', '', eff, flags=re.S), keep_popup=True)
                mn = re.search(r'承名[为]?\s*\{\{mdi\|square\}\}\s*|\{\{mdi\|square\}\}', eff)
                # Try explicit name after 承名为 or nested quotes
            continue
        # notes cell
        if line.startswith('|colspan=2') and ('※' in line or 'colspan=2 style' in line):
            eff = line.split('|', 2)[-1] if line.count('|') >= 2 else line
            # remove style attrs: cell content after last style pipe not trivial; regex for text after '|' following style
            mc = re.search(r'\|\s*((?:※|<).*)$', line)
            note = sv(mc.group(1) if mc else line, keep_popup=True)
            if note and note not in cur['notes']:
                cur['notes'].append(note)
                # if note contains 承名为NAME, capture
                mn = re.search(r'承名为\s*([^\s，。]+)', note)
                if mn: cur['awakened_name'] = mn.group(1).strip("'")
    # post-process awakened_name from awakened_effect/quote patterns
    for it in items:
        if not it['awakened_name']:
            for txt in (it['awakened_quote'], it['awakened_effect']):
                m = re.search(r"承名[为]?\s*([^\s，。'】]+)", txt)
                if m:
                    nm = m.group(1).strip("'")
                    if nm and nm not in ('square', '岁时', '为'): it['awakened_name'] = nm; break
        # normalize missing levels
        for lv in ('朦胧', '真切', '入髓'):
            it['levels'].setdefault(lv, '')
    return items

if __name__ == '__main__':
    its = parse_presences()
    print('count', len(its))
    for x in its:
        print(x['name'], x['iconId'], '|', x['motto'], '|', x['levels'], '| awake:', x['awakened_effect'], '| name:', x['awakened_name'], '| quote:', x['awakened_quote'], '| notes:', x['notes'])
