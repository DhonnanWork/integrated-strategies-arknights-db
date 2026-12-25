import re, json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from wiki_utils import *
ROOT = pathlib.Path(__file__).resolve().parent.parent

def parse_coins():
    text = (ROOT/'raw/pages/岁的界园志异__藏钱木盒.wiki').read_text(encoding='utf-8')
    # badge variable definitions (inside #vardefine:<name>|...)
    varmap = {}
    for m in re.finditer(r'\{\{#vardefine:\s*([A-Za-z0-9_]+)\|(.*?)\}\}(?=\{\{#vardefine|\{\{[Cc]box2|<!--)', text, re.S):
        name, body = m.group(1).strip(), m.group(2)
        mt = re.search(r'data-trigger="mouseenter focus">(.*?)</span>', body, re.S)
        if mt: varmap[name] = sv(mt.group(1))
    # coin rarity mapping from sections under 通宝稀有度
    rarity_by_id = {}
    rar_sec = extract_section(text, '通宝稀有度') or text[text.find('===通宝稀有度==='):text.find('===通宝交换规则===')]
    current_rar = ''
    for line in rar_sec.splitlines():
        if '普通通宝' in line: current_rar = '普通'
        elif '稀有通宝' in line: current_rar = '稀有'
        elif '绝世通宝' in line: current_rar = '绝世'
        for m in re.finditer(r'\{\{:岁的界园志异/通宝图标\|([^|}]+)\|([^|}]+)\|([^|}]+)', line):
            rarity_by_id[m.group(1).strip()] = current_rar
    # categories by H2 offset
    headings = [(m.start(), m.group(1).strip()) for m in re.finditer(r'^==([^=\n]+)==\s*$', text, re.M)]
    def section_at(pos):
        cat = ''
        for p, h in headings:
            if p < pos: cat = h
            else: break
        return cat
    items = []
    for t in top_level_templates(text):
        if t['name'] != ':岁的界园志异/通宝':
            continue
        n = t['parsed']['named']
        if 'ID' not in n or '名称' not in n: continue
        raw_badge = n.get('角标', '')
        codes = [c for c in re.findall(r'[A-Za-z0-9_]+', raw_badge) if c in varmap]
        cid = sv(n.get('ID', ''))
        item = {
            'id': cid,
            'name': sv(n.get('名称', '')),
            'coin_type': sv(n.get('币制', '')),
            'rarity': rarity_by_id.get(cid, ''),
            'category': section_at(t['start']),
            'price_silver': sv(n.get('售价', '')),
            'price_life': sv(n.get('售价2', '')),
            'effect': sv(n.get('效果', ''), keep_popup=True),
            'description': sv(n.get('描述', ''), keep_popup=True),
            'condition': sv(n.get('条件', ''), keep_popup=True),
            'acquisition': sv(n.get('获取', ''), keep_popup=True),
            'note': sv(n.get('备注', ''), keep_popup=True),
            'badges': [{'code': c, 'label': varmap.get(c, '')} for c in codes],
            'prts_url': 'https://prts.wiki/w/岁的界园志异/藏钱木盒#' + sv(n.get('名称', '')),
        }
        if not item['rarity']:
            if cid in ('rogue_5_copper_B_01','rogue_5_copper_B_02','rogue_5_copper_B_03','rogue_5_copper_B_04','rogue_5_copper_B_05'):
                item['rarity'] = '普通'
            elif item['price_silver'] == '4': item['rarity'] = '普通'
            elif item['price_silver'] == '8': item['rarity'] = '稀有'
            elif item['price_silver'] == '12': item['rarity'] = '绝世'
        items.append(item)
    # coin types (币制)
    types = []
    bt_sec = text[text.find('==币制=='):text.find('==品相==')]
    blines = bt_sec.splitlines()
    for i, line in enumerate(blines):
        m = re.search(r'通宝 币制 ([^|]+?)\.png', line)
        if m and i + 1 < len(blines):
            nm = re.search(r"'''([^']+)'''", line)
            cell = blines[i+1]
            parts = re.split(r'<br>', cell)
            desc = sv(parts[0]).lstrip('|').strip() if parts else ''
            motto = sv(parts[1]) if len(parts) > 1 else ''
            types.append({'id': m.group(1), 'name': nm.group(1) if nm else m.group(1), 'description': desc, 'motto': motto})
    # qualities
    qualities = []
    q_sec = text[text.find('==品相=='):text.find('==通宝目录==')]
    qlines = q_sec.splitlines()
    for i, line in enumerate(qlines):
        m = re.search(r'通宝 品相 ([^|]+?)\.png', line)
        if m:
            nm = re.search(r"'''([^']+)'''", line)
            effect = qlines[i+1] if i + 1 < len(qlines) else ''
            qualities.append({'iconId': m.group(1), 'name': nm.group(1) if nm else m.group(1), 'effect': sv(effect, keep_popup=True).lstrip('|').strip()})
    mechanism = sv(extract_section(text, '筹谋机制'), keep_popup=True)
    exchange = sv(extract_section(text, '通宝交换规则'), keep_popup=True)
    return {
        'coins': items,
        'coin_quality': {'types': types, 'qualities': qualities, 'count': len(qualities)},
        'mechanism': {'chenmou': mechanism, 'exchange_rules': exchange,
                      'rarity_pricing': {'普通': {'silver': '4', 'life': '2'}, '稀有': {'silver': '8', 'life': '3'}, '绝世': {'silver': '12', 'life': '4'}}},
        'variable_labels': varmap,
    }

if __name__ == '__main__':
    d = parse_coins()
    print('coins', len(d['coins']))
    print('types', collections.Counter(c['coin_type'] for c in d['coins']))
    print('rarity', collections.Counter(c['rarity'] for c in d['coins']))
    print('categories', collections.Counter(c['category'] for c in d['coins']))
    print('unmapped rarity', [c['id'] for c in d['coins'] if not c['rarity']])
    print('quality', json.dumps(d['coin_quality'], ensure_ascii=False, indent=1))
    print('types', d['coin_quality']['types'])
    print('vars', d['variable_labels'])
    print(json.dumps(d['coins'][0], ensure_ascii=False, indent=1))
    print(json.dumps(d['coins'][15], ensure_ascii=False, indent=1))
