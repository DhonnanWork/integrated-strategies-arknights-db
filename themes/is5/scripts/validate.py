#!/usr/bin/env python3
import json, glob, re, sys
from pathlib import Path
from collections import Counter
ROOT = Path('/tmp/opencode/is5-scrape')
J = ROOT/'data/json'; RAW = ROOT/'raw/templates'
sys.path.insert(0,str(ROOT/'scripts'))
from parse_templates import find_templates, parse_template_content

def rj(n): return json.loads((J/n).read_text(encoding='utf-8'))
errors=[]; warns=[]
for f in sorted(J.glob('*.json')):
    try: json.loads(f.read_text(encoding='utf-8'))
    except Exception as e: errors.append(f'JSON parse {f.name}: {e}')
print('JSON files:', len(list(J.glob('*.json'))))

# events vs raw
text=(RAW/'萨卡兹的无终奇语__事件一览.wiki').read_text(encoding='utf-8')
root=parse_template_content([c for _,_,c in find_templates(text) if c.startswith('ISEvent|')][0])
keys=[k for k in root['named'] if k.startswith('事件')]
raw_opts=0; raw_scenes=0
for k in keys:
    for _,_,c in find_templates(root['named'][k]):
        if c.startswith('ISEvent/scene'):
            raw_scenes+=1
            sc=parse_template_content(c)
            if '选项' in sc['named']:
                raw_opts+=sum(1 for _,_,oc in find_templates(sc['named']['选项']) if oc.startswith('ISEvent/choose'))
ev=rj('events.json')
print('events raw keys/scenes/options:',len(keys),raw_scenes,raw_opts,'json:',len(ev),sum(e['scene_count'] for e in ev),sum(e['option_count'] for e in ev))
if len(ev)!=len(keys): errors.append('events count mismatch')
if sum(e['option_count'] for e in ev)!=raw_opts: errors.append('options count mismatch')
if sum(e['scene_count'] for e in ev)!=raw_scenes: errors.append('scenes count mismatch')
check_keys=[e['key'] for e in ev]
if check_keys!=keys: warns.append('event key order differs from raw')
for e in ev:
    if not e['title'] or not e['description']: warns.append(f"event empty title/desc: {e['key']} {e['title']}")
    if e['option_count']==0 and e['key'] not in ('事件egg1',): warns.append(f"event with no options: {e['key']} {e['title']}")

# collectibles
cols=rj('collectibles.json')
ids=[c['id'] for c in cols]
print('collectibles:',len(cols),'unique',len(set(ids)),'range ok',sorted(ids)==[f'{i:03d}' for i in range(1,297)])
if sorted(ids)!=[f'{i:03d}' for i in range(1,297)]: errors.append('collectible ids gap')
for c in cols:
    if not c['name'] or not c['effect']: warns.append(f"collectible missing name/effect: {c['id']}")
    if not c['description']: warns.append(f"collectible missing desc: {c['id']} {c['name']}")
print('collectible empty desc',sum(1 for c in cols if not c['description']),'empty condition/acq/note ok')
print('badges count',Counter(b for c in cols for b in c['badges']).most_common(12))

# thoughts
th=rj('thoughts.json')
raw_th=0
for _,_,c in find_templates((RAW/'萨卡兹的无终奇语__佚散思维辑录.wiki').read_text(encoding='utf-8')):
    if c.startswith(':萨卡兹的无终奇语/思绪'):
        t=parse_template_content(c)
        if t['name']==':萨卡兹的无终奇语/思绪': raw_th+=1
print('thoughts raw/json:',raw_th,len(th),Counter(t['category'] for t in th))
if raw_th!=len(th): errors.append('thoughts count mismatch')
for t in th:
    if not t['name'] or not t['effect']: warns.append(f"thought missing name/effect: {t['name']}")

# stages
st=rj('stages.json'); titles=json.loads((ROOT/'raw/stage_titles.json').read_text(encoding='utf-8'))
print('stages json:',len(st),'titles raw:',len(titles),'match', [s['title'] for s in st]==titles)
if [s['title'] for s in st]!=titles: errors.append('stage titles mismatch')
raw_stage_files=len(glob.glob(str(ROOT/'raw/raw_stages/*.wiki')))
print('stage wikitext files:',raw_stage_files,'json with info:',sum(1 for s in st if s.get('normal')))
if raw_stage_files!=77: warns.append('unexpected raw stage file count')
ids=[s['id'] for s in st if s['id']]
print('unique stage ids:',len(ids),len(set(ids)))
if len(ids)!=len(set(ids)): errors.append('dup stage ids')
no_enemy=[s['title'] for s in st if not s.get('missing_source_page') and not s.get('enemies')]
print('stages with no enemy list:',no_enemy)
for s in st:
    if s.get('missing_source_page'): continue
    if not s['normal'].get('desc'): warns.append(f"stage no desc: {s['title']}")
    if not s.get('enemies'): warns.append(f"stage no enemies: {s['title']}")
print('stage cats:',Counter(s['category'] for s in st),'exp:',Counter(s['expansion'] for s in st))
print('challenge',sum(1 for s in st if s['challenge']),'rolling variants',sum(1 for s in st if s['rolling_ancestor_variant']))
# CSV rows
import csv
def nrows(n):
    with open(ROOT/'data/csv'/n, encoding='utf-8', newline='') as f:
        return sum(1 for _ in csv.reader(f))-1
csv_checks={'events.csv':50,'event_options.csv':263,'event_scenes.csv':236,'collectibles.csv':296,'thoughts.csv':54,'stages.csv':78,'endings.csv':6,'squads.csv':17,'difficulties.csv':19,'narrators.csv':8,'deep_exploration.csv':12,'eras.csv':9,'crafting.csv':14,'nodes.csv':14}
for n,exp in csv_checks.items():
    got=nrows(n)
    if got!=exp: errors.append(f'CSV {n} rows {got} != {exp}')
print('CSV row checks done')
# endings
en=rj('endings.json')
print('endings:',[(e['id'],e['title_cn'],len(e['unlock_steps'])) for e in en])
for e in en[:5]:
    if len(e['unlock_steps'])<2: warns.append(f"ending {e['id']} few unlock steps")
    if not e['bosses']: warns.append(f"ending {e['id']} no bosses")

print('\nERRORS:',len(errors))
for e in errors: print(' ERROR:',e)
print('WARNINGS:',len(warns))
for w in warns: print(' WARN:',w)
