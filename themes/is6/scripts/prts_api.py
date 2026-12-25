import urllib.request, urllib.parse, json, time, os, sys, re
H={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36','Accept':'application/json, text/plain, */*','Accept-Language':'zh-CN,zh;q=0.9,en;q=0.8','Referer':'https://prts.wiki/'}
API='https://prts.wiki/api.php'
def get_json(params, retries=4):
    params=dict(params); params.setdefault('format','json'); params.setdefault('formatversion','2')
    url=API+'?'+urllib.parse.urlencode(params)
    last=None
    for a in range(retries):
        try:
            req=urllib.request.Request(url,headers=H)
            with urllib.request.urlopen(req,timeout=60) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            last=e; time.sleep(1+a)
    raise last
def get_wikitext(title):
    d=get_json({'action':'parse','page':title,'prop':'wikitext','redirects':'1'})
    if 'error' in d: raise RuntimeError(f"{title}: {d['error']}")
    p=d['parse']
    return p['title'], p['wikitext'], d.get('parse',{}).get('revid')
def get_rendered(title):
    d=get_json({'action':'parse','page':title,'prop':'text|images','redirects':'1','disablelimitreport':'1'})
    if 'error' in d: raise RuntimeError(f"{title}: {d['error']}")
    p=d['parse']
    return p['title'], p['text'], p.get('images',[])
def allpages(prefix):
    out=[]; cont={}
    while True:
        params={'action':'query','list':'allpages','apprefix':prefix,'aplimit':'500','apnamespace':'0'}
        params.update(cont)
        d=get_json(params)
        out += [p['title'] for p in d.get('query',{}).get('allpages',[])]
        if 'continue' in d: cont=d['continue']
        else: break
    return out
