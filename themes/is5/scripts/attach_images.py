#!/usr/bin/env python3
import json
from pathlib import Path
ROOT = Path('/tmp/opencode/is5-scrape')
J = ROOT/'data/json'
manifest = json.loads((ROOT/'assets/images/manifest.json').read_text(encoding='utf-8'))
by = {}
for m in manifest:
    if m.get('ok') and m.get('path'):
        by[(m['type'], str(m['id']))] = m
def upd(fname, typ, idfield, pathfield='image_path', urlfield='image_url'):
    p = J/fname
    arr = json.loads(p.read_text(encoding='utf-8'))
    for x in arr:
        m = by.get((typ, str(x.get(idfield))))
        if m:
            x[pathfield] = m['path']; x[urlfield] = m['source_url']
        else:
            x[pathfield] = ''; x[urlfield] = ''
    p.write_text(json.dumps(arr, ensure_ascii=False, indent=2), encoding='utf-8')
    print('updated', fname, sum(1 for x in arr if x.get(pathfield)))
upd('collectibles.json', 'collectible', 'id')
upd('thoughts.json', 'thought', 'name')
upd('stages.json', 'stage', 'id')
upd('endings.json', 'ending', 'id')
upd('eras.json', 'era', 'num')
# meta theme image
mp = J/'meta.json'; meta = json.loads(mp.read_text(encoding='utf-8'))
tm = by.get(('theme','banner'))
if tm: meta['theme_image_path'] = tm['path']; meta['theme_image_url'] = tm['source_url']
mp.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')
print('meta theme', meta.get('theme_image_path'))
