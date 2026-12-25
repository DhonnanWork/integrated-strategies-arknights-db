#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, urllib.request, urllib.parse, time, sys, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROOT = Path('/tmp/opencode/is5-scrape')
IMG = ROOT / 'assets' / 'images'
HDRS = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    'Accept': '*/*',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Referer': 'https://prts.wiki/',
}
API_HDRS = {**HDRS, 'Accept': 'application/json, text/plain, */*'}
FORCE = '--force' in sys.argv

for sub in ('collectibles', 'thoughts', 'stages', 'endings', 'eras', 'theme'):
    (IMG / sub).mkdir(parents=True, exist_ok=True)

def download(url, dest, retries=4, timeout=90):
    if dest.exists() and dest.stat().st_size > 100 and not FORCE:
        return True, 'cached'
    last = ''
    for a in range(retries):
        try:
            req = urllib.request.Request(url, headers=HDRS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            if len(data) < 100:
                last = f'too small ({len(data)})'
            else:
                dest.write_bytes(data)
                return True, 'ok'
        except Exception as e:
            last = str(e)
            time.sleep(1 + a)
    return False, last

def to_jpeg(src, dest, max_w=1000, quality=84):
    try:
        im = Image.open(src).convert('RGB')
        if im.width > max_w:
            h = round(im.height * max_w / im.width)
            im = im.resize((max_w, h), Image.LANCZOS)
        im.save(dest, 'JPEG', quality=quality, optimize=True)
        return True
    except Exception as e:
        return False

def api_query(params):
    params = {**params, 'format': 'json', 'formatversion': '2'}
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request('https://prts.wiki/api.php', data=data, headers={**API_HDRS, 'Content-Type': 'application/x-www-form-urlencoded'})
    for a in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            time.sleep(2 + a * 2)
    return None

def get_imageinfo(titles, width):
    urls = {}
    for i in range(0, len(titles), 40):
        batch = titles[i:i+40]
        d = api_query({'action': 'query', 'titles': '|'.join(batch), 'prop': 'imageinfo', 'iiprop': 'url|size', 'iiurlwidth': str(width)})
        if not d: continue
        for pg in d.get('query', {}).get('pages', []):
            if pg.get('missing') or 'imageinfo' not in pg: continue
            ii = pg['imageinfo'][0]
            urls[pg['title']] = ii.get('thumburl') or ii.get('url')
    return urls

def main():
    cols = json.loads((ROOT/'data/json/collectibles.json').read_text(encoding='utf-8'))
    thoughts = json.loads((ROOT/'data/json/thoughts.json').read_text(encoding='utf-8'))
    stages = json.loads((ROOT/'data/json/stages.json').read_text(encoding='utf-8'))
    endings = json.loads((ROOT/'data/json/endings.json').read_text(encoding='utf-8'))
    eras = json.loads((ROOT/'data/json/eras.json').read_text(encoding='utf-8'))
    manifest = []
    tasks = []

    # 1. collectible icons
    for c in cols:
        icon = c.get('iconId') or ''
        url = f"https://torappu.prts.wiki/assets/roguelike_topic_itempic/{icon}.png"
        tasks.append(('collectible', c['id'], c['name'], IMG/'collectibles'/f"{c['id']}.png", url, 'image'))

    # 2. thought icons via API
    thought_titles = [f"File:思绪_{t['name']}.png" for t in thoughts]
    turls = get_imageinfo(thought_titles, 150)
    # key by normalized name
    turl_by_name = {}
    for title, u in turls.items():
        m = re.match(r'^(?:文件|File):思绪[ _](.+?)\.png$', title)
        if m: turl_by_name[m.group(1)] = u
    for t in thoughts:
        u = turl_by_name.get(t['name'])
        if u:
            tasks.append(('thought', t['name'], t['name'], IMG/'thoughts'/f"{t['name']}.png", u, 'image'))
        else:
            manifest.append({'type': 'thought', 'id': t['name'], 'name': t['name'], 'path': '', 'source_url': f"https://prts.wiki/w/文件:思绪_{t['name']}.png", 'ok': False, 'message': 'imageinfo not found'})

    # 3. stage maps
    for s in stages:
        if s.get('missing_source_page') or not s.get('id'):
            manifest.append({'type': 'stage', 'id': s.get('id') or s['title'], 'name': s['name'] or s['title'], 'path': '', 'source_url': '', 'ok': False, 'message': 'stage page missing / no stage id'})
            continue
        url = f"https://torappu.prts.wiki/assets/map_preview/{s['id']}.png"
        tasks.append(('stage', s['id'], s['name'], IMG/'stages'/f"{s['id']}.jpg", url, 'map'))

    # 4. ending CGs
    ending_files = {1: 'Avg pic rogue 4 34.png', 2: 'Avg pic rogue 4 35.png', 3: 'Avg pic rogue 4 36.png', 4: 'Avg pic rogue 4 39.png', 5: 'Avg pic rogue 4 47.png'}
    eurls = get_imageinfo([f'File:{v}' for v in ending_files.values()], 900)
    eurl_by_file = {}
    for title, u in eurls.items():
        m = re.match(r'^(?:文件|File):(.+)$', title)
        if m: eurl_by_file[m.group(1).replace('_', ' ')] = u
    for e in endings:
        if not isinstance(e.get('id'), int): continue
        f = ending_files.get(e['id'])
        u = eurl_by_file.get(f)
        if u:
            tasks.append(('ending', str(e['id']), f"{e['title_cn']} / {e['title_en']}", IMG/'endings'/f"ending_{e['id']:02d}.jpg", u, 'cg'))
        else:
            manifest.append({'type': 'ending', 'id': str(e['id']), 'name': e['title_cn'], 'path': '', 'source_url': f'https://prts.wiki/w/文件:{f}', 'ok': False, 'message': 'imageinfo not found'})

    # 5. era icons
    eratitles = [f"File:集成战略 5 年代 {e['num']}.png" for e in eras]
    erurls = get_imageinfo(eratitles, 200)
    er_by_num = {}
    for title, u in erurls.items():
        m = re.search(r'年代[ _](\d+)\.png', title)
        if m: er_by_num[int(m.group(1))] = u
    for e in eras:
        u = er_by_num.get(e['num'])
        if u:
            tasks.append(('era', str(e['num']), e['name'], IMG/'eras'/f"era_{e['num']}.png", u, 'image'))

    # 6. theme banner
    thurls = get_imageinfo(['File:主题图 萨卡兹的无终奇语.png'], 900)
    th_url = next(iter(thurls.values()), None)
    if th_url:
        tasks.append(('theme', 'banner', '主题图 萨卡兹的无终奇语', IMG/'theme'/'banner.jpg', th_url, 'cg'))

    def worker(t):
        typ, ident, name, dest, url, mode = t
        tmp = dest.with_suffix('.tmp.png') if mode in ('map', 'cg') else None
        if mode == 'map':
            ok, msg = download(url, tmp)
            if not ok:
                return (typ, ident, name, str(dest.relative_to(ROOT)), url, False, msg)
            if to_jpeg(tmp, dest, 1000, 82):
                try: tmp.unlink()
                except Exception: pass
                return (typ, ident, name, str(dest.relative_to(ROOT)), url, True, 'ok')
            return (typ, ident, name, str(dest.relative_to(ROOT)), url, False, 'resize failed')
        if mode == 'cg':
            ok, msg = download(url, tmp)
            if not ok:
                return (typ, ident, name, str(dest.relative_to(ROOT)), url, False, msg)
            if to_jpeg(tmp, dest, 1000, 84):
                try: tmp.unlink()
                except Exception: pass
                return (typ, ident, name, str(dest.relative_to(ROOT)), url, True, 'ok')
            return (typ, ident, name, str(dest.relative_to(ROOT)), url, False, 'resize failed')
        ok, msg = download(url, dest)
        return (typ, ident, name, str(dest.relative_to(ROOT)), url, ok, msg)

    with ThreadPoolExecutor(max_workers=10) as ex:
        results = list(ex.map(worker, tasks))
    for typ, ident, name, path, url, ok, msg in results:
        manifest.append({'type': typ, 'id': ident, 'name': name, 'path': path, 'source_url': url, 'ok': ok, 'message': msg})
    (IMG/'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
    ok_n = sum(1 for m in manifest if m['ok'])
    print(f'ok {ok_n}/{len(manifest)}')
    from collections import Counter
    print(Counter((m['type'], m['ok']) for m in manifest))
    for m in manifest:
        if not m['ok']: print('FAIL', m['type'], m['id'], m['name'], m['message'])

if __name__ == '__main__':
    main()
