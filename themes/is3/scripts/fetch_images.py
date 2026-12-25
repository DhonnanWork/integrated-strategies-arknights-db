#!/usr/bin/env python3
"""Download IS3 collectible icons, stage maps, ending CGs and symbol icons from PRTS."""
import concurrent.futures, json, sys, time, urllib.request, urllib.parse, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data' / 'json'
IMG = ROOT / 'assets' / 'images'
HDRS = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
    'Accept': 'image/avif,image/webp,image/apng,image/*,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Referer': 'https://prts.wiki/',
}
API_HDRS = dict(HDRS, Accept='application/json, text/plain, */*')
FORCE = '--force' in sys.argv
for sub in ('collectibles','stages','endings','symbols'):
    (IMG / sub).mkdir(parents=True, exist_ok=True)

def api(params):
    params = dict(params); params.update({'format':'json','formatversion':'2'})
    url = 'https://prts.wiki/api.php?' + urllib.parse.urlencode(params)
    for a in range(4):
        try:
            req = urllib.request.Request(url, headers=API_HDRS)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            print('api retry', a, e, file=sys.stderr); time.sleep(2+a*2)
    return {}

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
            last = str(e); time.sleep(1+a)
    return False, last

def make_jpeg(src, dest, max_w=1000, quality=82):
    try:
        from PIL import Image
        im = Image.open(src).convert('RGB')
        if im.width > max_w:
            h = round(im.height * max_w / im.width)
            im = im.resize((max_w, h), Image.LANCZOS)
        im.save(dest, 'JPEG', quality=quality, optimize=True)
        return True, 'ok'
    except Exception as e:
        return False, f'resize failed: {e}'

def resolve_files(titles):
    """titles like '文件:xxx.png' -> {'文件:xxx.png': {'url':..., 'thumburl':...}}"""
    out = {}
    for i in range(0, len(titles), 40):
        batch = titles[i:i+40]
        d = api({'action':'query','titles':'|'.join(batch),'prop':'imageinfo','iiprop':'url|size','iiurlwidth':'900'})
        for p in d.get('query',{}).get('pages',[]):
            ii = p.get('imageinfo', [{}])[0]
            out[p['title']] = {'url': ii.get('url',''), 'thumburl': ii.get('thumburl','')}
    return out

def main():
    cols = json.loads((DATA / 'collectibles.json').read_text(encoding='utf-8'))
    stages = json.loads((DATA / 'stages.json').read_text(encoding='utf-8'))
    endings = json.loads((DATA / 'endings.json').read_text(encoding='utf-8'))
    symbols = json.loads((DATA / 'symbols.json').read_text(encoding='utf-8'))

    tasks = []  # (type, id, name, dest, url, mode, filename_resolver_key)
    file_titles = []
    for e in endings:
        fn = e.get('image_file') or ''
        if fn:
            file_titles.append('文件:' + fn + '.png')
    for cat, rows in symbols.items():
        for r in rows:
            if r.get('image'):
                file_titles.append('文件:' + r['image'])
    resolved = resolve_files(sorted(set(file_titles)))

    for c in cols:
        icon = c.get('iconId') or ''
        url = f"https://torappu.prts.wiki/assets/roguelike_topic_itempic/{icon}.png"
        tasks.append(('collectible', c['id'], c['name'], IMG/'collectibles'/f"{c['id']}.png", url, 'image'))
    for s in stages:
        sid = s.get('id') or ''
        if sid:
            url = f"https://torappu.prts.wiki/assets/map_preview/{sid}.png"
            tasks.append(('stage', s['title'], s['name'], IMG/'stages'/f"{sid}.jpg", url, 'map'))
    for e in endings:
        fn = e.get('image_file') or ''
        key = '文件:' + fn + '.png'
        url = resolved.get(key, {}).get('thumburl') or resolved.get(key, {}).get('url') or ''
        if url:
            tasks.append(('ending', str(e['id']), e['name'], IMG/'endings'/f"ending_{e['id']}.jpg", url, 'ending'))
    for cat, rows in symbols.items():
        for r in rows:
            key = '文件:' + r.get('image','')
            url = resolved.get(key, {}).get('url') or resolved.get(key, {}).get('thumburl') or ''
            if url:
                tasks.append(('symbol', r['id'], r['name'], IMG/'symbols'/f"{r['id']}.png", url, 'image'))
            else:
                tasks.append(('symbol', r['id'], r['name'], IMG/'symbols'/f"{r['id']}.png", '', 'image'))

    def worker(t):
        typ, ident, name, dest, url, mode = t
        rel = str(dest.relative_to(ROOT))
        if not url:
            return {'type': typ, 'id': ident, 'name': name, 'path': rel, 'source_url': url, 'ok': False, 'message': 'no url resolved'}
        if mode == 'image':
            ok, msg = download(url, dest)
            return {'type': typ, 'id': ident, 'name': name, 'path': rel, 'source_url': url, 'ok': ok, 'message': msg}
        tmp = dest.with_suffix('.tmp.png')
        ok, msg = download(url, tmp)
        if not ok:
            return {'type': typ, 'id': ident, 'name': name, 'path': rel, 'source_url': url, 'ok': False, 'message': msg}
        max_w = 1000 if mode == 'map' else 900
        ok2, msg2 = make_jpeg(tmp, dest, max_w, 82)
        try:
            if ok2:
                tmp.unlink()
        except Exception:
            pass
        return {'type': typ, 'id': ident, 'name': name, 'path': rel, 'source_url': url, 'ok': ok2, 'message': msg2}

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(worker, tasks))
    manifest = results
    (IMG / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
    from collections import Counter
    print('total', len(results), Counter((m['type'], m['ok']) for m in manifest))
    for m in manifest:
        if not m['ok']:
            print('FAIL', m)

if __name__ == '__main__':
    main()
