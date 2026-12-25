import re, json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from wiki_utils import *

ROOT = pathlib.Path(__file__).resolve().parent.parent

def badge_map():
    text = (ROOT/'raw/pages/模板_收藏品__角标.wiki').read_text(encoding='utf-8')
    out = {}
    for m in re.finditer(r'^\|([A-Za-z0-9_]+)=\s*\n?(.*?)(?=\n\|[A-Za-z0-9_#]+=|\n\|#default)', text, re.M|re.S):
        code, body = m.group(1), m.group(2)
        if code in ('notrade_rogue_2',): pass
        mb = re.search(r'data-trigger="mouseenter focus">(.*?)</span>', body, re.S)
        if mb:
            desc = sv(mb.group(1))
        else:
            desc = sv(body)
        out[code] = desc
    return out

def parse_collectibles():
    text = (ROOT/'raw/pages/岁的界园志异__珍玩集册.wiki').read_text(encoding='utf-8')
    bmap = badge_map()
    # record sections by offsets
    headings = [(m.start(), m.group(1).strip()) for m in re.finditer(r'^==([^=\n]+)==\s*$', text, re.M)]
    def category_at(pos):
        cat = ''
        for p, h in headings:
            if p < pos: cat = h
            else: break
        # normalize "编号.001-015 多元奇物" -> "多元奇物"
        return re.sub(r'^编号\.[0-9\-]+\s*', '', cat)
    items = []
    for t in top_level_templates(text):
        if t['name'] not in ('收藏品',):
            continue
        n = t['parsed']['named']
        if 'ID' not in n or '名称' not in n:
            continue
        badges_raw = sv(n.get('角标', ''), keep_popup=True)
        # codes may be separated by whitespace/newlines
        codes = re.findall(r'[A-Za-z0-9_]+', n.get('角标', ''))
        # keep only codes known to badge_map
        codes = [c for c in codes if c in bmap]
        rarity = sv(n.get('稀有度', ''))
        rmap = {'0': '低稀有度', '1': '中稀有度', '2': '高稀有度'}
        item = {
            'id': sv(n.get('ID', '')),
            'name': sv(n.get('名称', '')),
            'iconId': sv(n.get('iconId', '')),
            'rarity': rarity,
            'rarity_name': rmap.get(rarity, rarity),
            'category': category_at(t['start']),
            'price': sv(n.get('售价', '')),
            'price2': sv(n.get('售价2', '')),
            'currency': sv(n.get('货币', '源石锭')) if sv(n.get('售价', '')) else '',
            'currency2': sv(n.get('货币2', '目标生命')) if n.get('售价2') else '',
            'effect': sv(n.get('效果', ''), keep_popup=True),
            'unpatched_effect': sv(n.get('未修正效果', '')) if n.get('未修正效果') else '',
            'description': sv(n.get('描述', ''), keep_popup=True),
            'condition': sv(n.get('条件', ''), keep_popup=True),
            'acquisition': sv(n.get('获取', ''), keep_popup=True),
            'note': sv(n.get('备注', ''), keep_popup=True),
            'badges': [{'code': c, 'label': bmap.get(c, '')} for c in codes],
            'prts_url': 'https://prts.wiki/w/岁的界园志异/珍玩集册#' + sv(n.get('名称', '')),
        }
        items.append(item)
    return items, bmap

if __name__ == '__main__':
    items, bmap = parse_collectibles()
    print('count', len(items))
    print('rarities', collections.Counter((i['rarity'], i['rarity_name']) for i in items))
    print('categories', collections.Counter(i['category'] for i in items))
    print('prices', collections.Counter((i['price'], i['price2'], i['currency'], i['currency2']) for i in items))
    print('badge map', json.dumps(bmap, ensure_ascii=False, indent=1))
    for i in items[:2] + [x for x in items if x['price'] or x['price2']][:4]: print(json.dumps(i, ensure_ascii=False, indent=1))
