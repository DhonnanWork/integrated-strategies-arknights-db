#!/usr/bin/env python3
import urllib.request, urllib.parse, json, time, re, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path('/tmp/opencode/is5-scrape')
HDRS={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36','Accept':'application/json','Accept-Language':'zh-CN,zh;q=0.9','Referer':'https://prts.wiki/'}
def api(params):
    params={**params,'format':'json','formatversion':'2'}
    req=urllib.request.Request('https://prts.wiki/api.php?'+urllib.parse.urlencode(params),headers=HDRS)
    for a in range(5):
        try:
            return json.loads(urllib.request.urlopen(req,timeout=60).read().decode())
        except Exception as e:
            time.sleep(2+a*2)
    return None
sec=open(ROOT/'raw/templates/关卡一览__活动关卡.wiki',encoding='utf-8').read().split('==萨卡兹的无终奇语==')[1].split('\n==',1)[0]
titles=[]
for m in re.finditer(r'\[\[([^|\[\]#]+)', sec):
    t=m.group(1).strip()
    if ('ISW' in t or '?' in t) and t not in titles: titles.append(t)
(ROOT/'raw/stages').mkdir(parents=True,exist_ok=True)
def fetch(title):
    d=api({'action':'parse','page':title,'prop':'wikitext','format':'json','formatversion':'2'})
    if not d or 'parse' not in d:
        return title, None
    wt=d['parse']['wikitext']
    safe=title.replace('/','_').replace('?','_')
    (ROOT/'raw/raw_stages'/f'{safe}.wiki').parent.mkdir(exist_ok=True)
    (ROOT/'raw/raw_stages'/f'{safe}.wiki').write_text(wt,encoding='utf-8')
    return title, len(wt)
(ROOT/'raw/raw_stages').mkdir(exist_ok=True)
with ThreadPoolExecutor(max_workers=4) as ex:
    res=list(ex.map(fetch,titles))
json.dump(titles,open(ROOT/'raw/stage_titles.json','w'),ensure_ascii=False,indent=1)
print('total',len(titles),'ok',sum(1 for _,n in res if n),'fail',[t for t,n in res if not n])
for t,n in res:
    print(n,t)
