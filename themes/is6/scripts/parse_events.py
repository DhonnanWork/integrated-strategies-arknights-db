import re, json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from wiki_utils import *
ROOT = pathlib.Path(__file__).resolve().parent.parent

def parse_choose(c):
    t = parse_template_content(c)
    typ = t['pos'][0] if t['pos'] else ''
    n = t['named']
    opt = {
        'type': typ,
        'label': sv(t['pos'][1]) if len(t['pos']) > 1 else '',
        'icon': sv(t['pos'][2]) if len(t['pos']) > 2 and typ in ('simple','guide') else '',
        'result': sv(n.get('desc1', '')),
        'extra': sv(n.get('desc2', '')),
        'dest': None,
        'collection_id': None,
        'item_name': None,
        'custom_icon': None,
        'sub_choices': [],
    }
    if not opt['label'] and opt['result']:
        opt['label'] = opt['result']
    if n.get('dest') is not None and n.get('dest', '').strip().lstrip('-').isdigit():
        opt['dest'] = int(n['dest'].strip())
    if typ == 'collection2':
        opt['collection_id'] = sv(t['pos'][2]) if len(t['pos']) > 2 else ''
    elif typ == 'item':
        opt['item_name'] = sv(t['pos'][2]) if len(t['pos']) > 2 else ''
    elif typ == 'custom':
        opt['custom_icon'] = sv(t['pos'][2]) if len(t['pos']) > 2 else ''
    sc = n.get('subChoose', '')
    if sc:
        for chunk in sc.split(';;'):
            if ';' in chunk:
                lab, d = chunk.rsplit(';', 1)
            else:
                lab, d = chunk, ''
            d = d.strip()
            opt['sub_choices'].append({'label': sv(lab), 'dest': int(d) if d.lstrip('-').isdigit() else None})
    if typ == 'desc':
        opt['label'] = opt['result']
        opt['result'] = ''
    return opt

def parse_events_page(path, default_type='', prefix='main'):
    text = path.read_text(encoding='utf-8')
    # Repair one malformed scene in PRTS wikitext where |选项= is missing before a choose template
    text = text.replace('糊弄过去。\n{{ISEvent/choose', '糊弄过去。|选项={{ISEvent/choose')
    roots = [t for t in find_templates(text) if t[2].startswith('ISEvent|') or t[2].startswith('ISEvent\n')]
    events = []
    current_type = default_type
    for _, _, rc in roots:
        root = parse_template_content(rc)
        for key, val in root['named'].items():
            if not key.startswith('事件'):
                continue
            raw_scenes = []
            for _, _, sc in find_templates(val):
                if sc.startswith('ISEvent/scene') or sc.startswith('ISEvent/scene|'):
                    raw_scenes.append(parse_template_content(sc))
            if not raw_scenes:
                continue
            # category propagation
            first_named = raw_scenes[0]['named']
            if first_named.get('etype'):
                current_type = sv(first_named['etype'])
            scenes = []
            for idx, sc in enumerate(raw_scenes):
                pos = sc['pos']; n = sc['named']
                opts = []
                if '选项' in n:
                    for _, _, oc in find_templates(n['选项']):
                        if oc.startswith('ISEvent/choose'):
                            opts.append(parse_choose(oc))
                scenes.append({
                    'index': idx,
                    'id': sv(pos[0]) if len(pos) > 0 else '',
                    'image': sv(pos[1]) if len(pos) > 1 else '',
                    'title': sv(pos[2]) if len(pos) > 2 else '',
                    'description': sv(pos[3]) if len(pos) > 3 else '',
                    'edesc': sv(n.get('edesc', '')) if n.get('edesc') else '',
                    'ename': sv(n.get('ename', '')) if n.get('ename') else '',
                    'prtsinfo': bool(n.get('prtsinfo')),
                    'options': opts,
                })
            # resolve dest -> target scene label
            for sc in scenes:
                for o in sc['options']:
                    if o['dest'] is not None and 0 <= o['dest'] < len(scenes):
                        ts = scenes[o['dest']]
                        o['dest_scene'] = ts['title'] or ts['id']
                    else:
                        o['dest_scene'] = ''
                    for sub in o['sub_choices']:
                        d = sub['dest']
                        sub['dest_scene'] = (scenes[d]['title'] or scenes[d]['id']) if d is not None and 0 <= d < len(scenes) else ''
            sc0 = scenes[0]
            title = sc0['ename'] or sc0['title'] or key
            etype = current_type or sy if False else current_type
            floors = sv(first_named.get('floor', ''))
            events.append({
                'key': key,
                'title': title,
                'type': current_type,
                'floors': floors,
                'description': sc0['description'],
                'notes': [sc0['edesc']] if sc0['edesc'] else [],
                'scene_count': len(scenes),
                'option_count': sum(len(s['options']) for s in scenes),
                'options': sc0['options'],
                'outcomes': [
                    {'scene_index': s['index'], 'id': s['id'], 'title': s['title'], 'description': s['description'],
                     'edesc': s['edesc'], 'options': s['options']}
                    for s in scenes[1:]
                ],
                'scenes': scenes,
                'prts_url': 'https://prts.wiki/w/岁的界园志异/事件一览#' + title + ('' if prefix == 'main' else ''),
            })
    return events

def parse_all_events():
    events = parse_events_page(ROOT/'raw/pages/岁的界园志异__事件一览.wiki', default_type='不期而遇', prefix='main')
    agent = parse_events_page(ROOT/'raw/pages/岁的界园志异__事件一览__代理人.wiki', default_type='代理人', prefix='agent')
    return events, agent

if __name__ == '__main__':
    ev, ag = parse_all_events()
    print('events', len(ev), 'scenes', sum(e['scene_count'] for e in ev), 'options', sum(e['option_count'] for e in ev))
    print('types', collections.Counter(e['type'] for e in ev))
    print('agent', len(ag), [(e['key'], e['title'], e['type'], e['scene_count'], e['option_count']) for e in ag])
    print('no title', [e['key'] for e in ev if not e['title']])
    dup = [t for t,c in collections.Counter(e['title'] for e in ev).items() if c>1]
    print('dup titles', dup)
    for e in ev:
        if e['type'] in ('不期而遇',) or e['key'] in ('事件double3',):
            print(e['key'], e['type'], e['title'], e['floors'], e['scene_count'], e['option_count'], e['description'][:40])
    print('---sample event double3---')
    e = next(x for x in ev if x['key']=='事件double3')
    print(json.dumps({k:v for k,v in e.items() if k not in ('scenes','outcomes')}, ensure_ascii=False, indent=1)[:3000])
