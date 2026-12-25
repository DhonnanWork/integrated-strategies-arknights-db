#!/usr/bin/env python3
import concurrent.futures, json, sys, time, urllib.request, urllib.parse, pathlib
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from prts_api import get_json
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT/'data/json'; IMG = ROOT/'assets/images'
HDRS = {
    'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
    'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Referer': 'https://prts.wiki/',
}
FORCE = '--force' in sys.argv
for sub in ('collectibles','coins','stages','endings','presences'):
    (IMG/sub).mkdir(parents=True, exist_ok=True)

def download(url, dest, retries=4, timeout=60):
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
            last = str(e); time.sleep(1 + a)
    return False, last

def imageinfo_url(file_title, width=300):
    d = get_json({'action':'query','titles':file_title,'prop':'imageinfo','iiprop':'url','iiurlwidth':str(width)})
    pages = d.get('query',{}).get('pages',[])
    for p in pages:
        ii = p.get('imageinfo')
        if ii:
            return ii[0].get('thumburl') or ii[0].get('url')
    return ''

def make_jpeg(src_png, dest_jpg, max_w=1000, quality=82):
    try:
        im = Image.open(src_png).convert('RGB')
        if im.width > max_w:
            h = round(im.height * max_w / im.width)
            im = im.resize((max_w, h), Image.LANCZOS)
        im.save(dest_jpg, 'JPEG', quality=quality, optimize=True)
        return True
    except Exception as e:
        print('resize failed', src_png, e)
        return False

def main():
    collectibles = json.loads((DATA/'collectibles.json').read_text(encoding='utf-8'))
    coins = json.loads((DATA/'coins.json').read_text(encoding='utf-8'))['coins']
    stages = json.loads((DATA/'stages.json').read_text(encoding='utf-8'))
    endings = json.loads((DATA/'endings.json').read_text(encoding='utf-8'))
    presences = json.loads((DATA/'presences.json').read_text(encoding='utf-8'))
    tasks = []
    for c in collectibles:
        url = f'https://torappu.prts.wiki/assets/roguelike_topic_itempic/{c["iconId"]}.png'
        tasks.append({'type':'collectible','id':c['id'],'name':c['name'],'dest':IMG/'collectibles'/f'{c["id"]}.png','url':url,'mode':'raw'})
    for c in coins:
        url = f'https://torappu.prts.wiki/assets/roguelike_topic_itempic/{c["id"]}.png'
        tasks.append({'type':'coin','id':c['id'],'name':c['name'],'dest':IMG/'coins'/f'{c["id"]}.png','url':url,'mode':'raw'})
    for s in stages:
        if not s.get('id'): continue
        url = f'https://torappu.prts.wiki/assets/map_preview/{s["id"]}.png'
        tasks.append({'type':'stage','id':s['id'],'name':s['title'],'dest':IMG/'stages'/f'{s["id"]}.jpg','url':url,'mode':'map'})
    for e in endings:
        num = e['screenshot'].replace('Avg_pic_rogue_5_','').replace('.png','')
        url = imageinfo_url(f'File:Avg pic rogue 5 {num}.png', 900)
        tasks.append({'type':'ending','id':str(e['id']),'name':e['name'],'dest':IMG/'endings'/f'ending_{e["id"]}.jpg','url':url,'mode':'image'})
    for p in presences:
        url = imageinfo_url(f'File:集成战略 6 岁时 {p["iconId"]}.png', 300)
        tasks.append({'type':'presence','id':p['iconId'],'name':p['name'],'dest':IMG/'presences'/f'{p["iconId"]}.png','url':url,'mode':'image'})
    # cache imageinfo lookup results? fine, 17 calls
    def worker(t):
        typ, ident, name, dest, url, mode = t['type'], t['id'], t['name'], t['dest'], t['url'], t['mode']
        rel = str(dest.relative_to(ROOT))
        if not url:
            return {'type':typ,'id':ident,'name':name,'path':rel,'source_url':'','ok':False,'message':'no URL resolved'}
        if mode == 'map':
            tmp = dest.with_suffix('.tmp.png')
            ok, msg = download(url, tmp)
            if not ok:
                return {'type':typ,'id':ident,'name':name,'path':rel,'source_url':url,'ok':False,'message':msg}
            if make_jpeg(tmp, dest, 1000, 82):
                try: tmp.unlink()
                except Exception: pass
                return {'type':typ,'id':ident,'name':name,'path':rel,'source_url':url,'ok':True,'message':'ok (map resized to JPEG)'}
            return {'type':typ,'id':ident,'name':name,'path':rel,'source_url':url,'ok':False,'message':'resize failed'}
        ok, msg = download(url, dest)
        return {'type':typ,'id':ident,'name':name,'path':rel,'source_url':url,'ok':ok,'message':msg}
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        results = list(ex.map(worker, tasks))
    (IMG/'manifest.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    from collections import Counter
    print('total tasks', len(results), 'ok', sum(1 for r in results if r['ok']), 'fail', sum(1 for r in results if not r['ok']))
    print(Counter((r['type'], r['ok']) for r in results))
    for r in results:
        if not r['ok']: print('FAIL', r['type'], r['id'], r['name'], r['message'])
if __name__ == '__main__':
    main()
