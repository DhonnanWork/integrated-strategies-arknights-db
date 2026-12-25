#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, csv, re
from pathlib import Path
ROOT = Path('/tmp/opencode/is5-scrape')
J = ROOT / 'data' / 'json'
C = ROOT / 'data' / 'csv'
C.mkdir(parents=True, exist_ok=True)

def rj(n): return json.loads((J / n).read_text(encoding='utf-8'))
def write_csv(name, rows, headers=None):
    if headers is None:
        headers = list(rows[0].keys()) if rows else []
    with open(C / name, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=headers, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in r.items()})
    print('wrote', name, len(rows), 'rows')

def main():
    events = rj('events.json')
    write_csv('events.csv', [{
        'key': e['key'], 'title': e['title'], 'type': e['type'], 'floors': e['floors'],
        'description': e['description'], 'image': e['image'], 'scene_count': e['scene_count'],
        'option_count': e['option_count'], 'notes': ' | '.join(e.get('notes', [])),
    } for e in events], ['key','title','type','floors','description','image','scene_count','option_count','notes'])
    opts = []
    scenes = []
    for e in events:
        for s in e['scenes']:
            scenes.append({
                'event_key': e['key'], 'event_title': e['title'], 'event_type': e['type'],
                'scene_index': s['index'], 'scene_label': s['label'], 'scene_title': s['title'],
                'image': s['image'], 'text': s['text'], 'option_count': len(s['options']),
            })
            for oi, o in enumerate(s['options']):
                opts.append({
                    'event_key': e['key'], 'event_title': e['title'], 'event_type': e['type'],
                    'scene_index': s['index'], 'scene_label': s['label'], 'option_index': oi,
                    'mode': o['mode'], 'label': o['label'], 'icon': o['icon'], 'iconId': o['iconId'],
                    'result': o['result'], 'requirement': o['requirement'], 'dest': o['dest'],
                })
    write_csv('event_options.csv', opts)
    write_csv('event_scenes.csv', scenes)

    cols = rj('collectibles.json')
    write_csv('collectibles.csv', [{
        'id': c['id'], 'name': c['name'], 'category': c['category'], 'rarity': c['rarity'],
        'price': c['price'], 'iconId': c['iconId'], 'badges': ','.join(c['badges']),
        'effect': c['effect'], 'description': c['description'], 'condition': c['condition'],
        'acquisition': c['acquisition'], 'acquisition_method': c['acquisition_method'], 'note': c['note'], 'image_path': c.get('image_path',''),
    } for c in cols])

    th = rj('thoughts.json')
    write_csv('thoughts.csv', [{
        'id': t['id'], 'name': t['name'], 'category': t['category'], 'rarity': t['rarity'],
        'item_rarity': t['item_rarity'], 'load': t['load'], 'price': t['price'], 'effect': t['effect'],
        'description': t['description'], 'condition': t['condition'], 'acquisition': t['acquisition'],
        'note': t['note'], 'badges': ','.join(t['badges']), 'image_path': t.get('image_path',''),
    } for t in th])

    stages = rj('stages.json')
    srows, erows, erows2, drows = [], [], [], []
    for s in stages:
        n = s.get('normal') or {}
        em = s.get('emergency') or []
        srows.append({
            'title': s['title'], 'name': s.get('name',''), 'code': s.get('code',''), 'id': s.get('id',''),
            'category': s.get('category',''), 'floor': s.get('floor',''), 'expansion': s.get('expansion',''),
            'challenge': s.get('challenge', False), 'rolling_ancestor_variant': s.get('rolling_ancestor_variant', False),
            'normal_difficulty': n.get('difficulty',''), 'deploy_limit': n.get('deploy_limit',''),
            'initial_cost': n.get('initial_cost',''), 'cost_limit': n.get('cost_limit',''),
            'life_points': n.get('life_points',''), 'enemy_count': n.get('enemy_count',''),
            'map_size': n.get('map_size',''), 'min_time': n.get('min_time',''),
            'desc': s.get('desc','') or n.get('desc',''),
            'intel': n.get('intel',''), 'emergency_count': len(em),
            'enemy_kind_count': len({e['name'] for e in s.get('enemies', [])}),
            'device_names': ' | '.join(d.get('装置名称','') for d in s.get('devices', [])),
            'era_thorns_quickcheck': s.get('era_thorns_quickcheck',''),
            'enemy_count_quickcheck': s.get('enemy_count_quickcheck',''),
            'missing_source_page': s.get('missing_source_page', False), 'image_path': s.get('image_path',''),
        })
        for e in s.get('enemies', []):
            erows.append({
                'stage_title': s['title'], 'stage_id': s.get('id',''), 'floor': s.get('floor',''),
                'group': e.get('group',''), 'slot': e['slot'], 'enemy_name': e['name'],
                'display_name': e.get('display_name',''), 'count': e.get('count',''),
                'min_count': e.get('min_count',''), 'level': e.get('level',''),
                'stats': e.get('stats', {}),
            })
        for d in s.get('devices', []):
            drows.append({'stage_title': s['title'], 'stage_id': s.get('id',''), 'floor': s.get('floor',''),
                          'section': d.get('_section',''), **{k: v for k, v in d.items() if k != '_section'}})
        for x in em:
            erows2.append({
                'stage_title': s['title'], 'stage_id': s.get('id',''), 'template': x.get('template',''),
                'subtype': x.get('subtype',''), 'difficulty': x.get('difficulty',''),
                'desc': x.get('desc',''), 'intel': x.get('intel',''),
                'deploy_limit': x.get('deploy_limit',''), 'initial_cost': x.get('initial_cost',''),
                'cost_limit': x.get('cost_limit',''), 'life_points': x.get('life_points',''),
                'enemy_count': x.get('enemy_count',''), 'map_size': x.get('map_size',''),
            })
    write_csv('stages.csv', srows)
    write_csv('stage_enemies.csv', erows)
    write_csv('stage_devices.csv', drows)
    write_csv('stage_emergency.csv', erows2)

    endings = rj('endings.json')
    write_csv('endings.csv', [{
        'id': e['id'], 'order': e['order'], 'key': e['key'], 'title_cn': e['title_cn'],
        'title_en': e['title_en'], 'subtitle': e.get('subtitle',''), 'condition': e['condition'],
        'bosses': ' | '.join(e.get('bosses', [])), 'boss_stages': ' | '.join(e.get('boss_stage_titles', [])),
        'unlock_steps': '\n'.join(f'{i+1}. {x}' for i, x in enumerate(e.get('unlock_steps', []))),
        'story_parts': ' | '.join(f"PART {p['part']}: {p['title']} ({p['requirement']})" for p in e.get('story_parts', [])),
    } for e in endings])

    write_csv('squads.csv', rj('squads.json'))
    write_csv('difficulties.csv', rj('difficulties.json'))
    narrs = rj('narrators.json')
    write_csv('narrators.csv', [{
        'month': n['month'], 'title': n['title'], 'title_en': n['title_en'], 'operator': n['operator'],
        'quote': n['quote'], 'task': n['task'], 'restricted_squads': '; '.join(f"{s['id']}:{s['name']}" for s in n['restricted_squads']),
        'recruit_classes': ','.join(n['recruit_classes']),
        'initial_collectibles': '; '.join(f"{c['id']} {c['name']}" for c in n['initial_collectibles']),
        'initial_state': n['initial_state'], 'rewards': '; '.join(f"{r['name']}x{r['amount']}" for r in n['rewards']),
    } for n in narrs])
    deep = rj('deep_exploration.json')
    write_csv('deep_exploration.csv', [{
        'chapter': d['chapter'], 'chapter_unlock': d['chapter_unlock'], 'name': d['name'], 'quote': d['quote'],
        'goal': d['goal'], 'recruit_restriction': d['recruit_restriction'],
        'initial_collectible_ids': ','.join(d['initial_collectible_ids']), 'squad_restriction': d['squad_restriction'],
        'special_environment': d['special_environment'],
        'rewards': '; '.join(f"{r['name']}x{r['amount']}" for r in d['rewards']),
    } for d in deep])
    eras = rj('eras.json')
    write_csv('eras.csv', [{
        'num': e['num'], 'name': e['name'], 'quote': e['quote'], 'duration': e['duration'],
        'effect_forming': e['effects'].get('成型期',''), 'effect_expanding': e['effects'].get('扩张期',''),
        'effect_peak': e['effects'].get('鼎盛期',''), 'notes': ' | '.join(e['notes']),
    } for e in eras])
    write_csv('crafting.csv', [{
        'inputs': ' + '.join(c['inputs']), 'output': c['output'], 'output_type': c.get('output_type',''),
        'output_id': c.get('output_id',''),
    } for c in rj('crafting.json')])
    write_csv('nodes.csv', rj('nodes.json'))

if __name__ == '__main__':
    main()
