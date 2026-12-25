#!/usr/bin/env python3
import urllib.request, urllib.parse, json, time, os, sys, concurrent.futures
from pathlib import Path
ROOT=Path('/tmp/opencode/is5-scrape')
HDRS={
 'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
 'Accept':'application/json, text/plain, */*',
 'Accept-Language':'zh-CN,zh;q=0.9,en;q=0.8',
 'Referer':'https://prts.wiki/',
}
def api(params):
    params={**params,'format':'json','formatversion':'2'}
    data=urllib.parse.urlencode(params).encode()
    req=urllib.request.Request('https://prts.wiki/api.php',data=data,headers={**HDRS,'Content-Type':'application/x-www-form-urlencoded'})
    last=None
    for a in range(5):
        try:
            with urllib.request.urlopen(req,timeout=90) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            last=e; time.sleep(2+a*2)
    print('FAIL',params.get('page'),last)
    return None
def fetch(title):
    p={'action':'parse','page':title,'prop':'wikitext','format':'json','formatversion':'2'}
    d=api(p)
    if d and 'parse' in d:
        return d['parse']['wikitext']
    return None
def fetch_html(title):
    p={'action':'parse','page':title,'prop':'text','format':'json','formatversion':'2'}
    d=api(p)
    if d and 'parse' in d:
        return d['parse']['text']
    return None
pages=[
 '萨卡兹的无终奇语','萨卡兹的无终奇语/事件一览','萨卡兹的无终奇语/佚散思维辑录',
 '萨卡兹的无终奇语/关卡敌人数量速查','萨卡兹的无终奇语/巫仪档案库','萨卡兹的无终奇语/年代之刺速查',
 '萨卡兹的无终奇语/思绪','萨卡兹的无终奇语/思绪图标','萨卡兹的无终奇语/想象实体图鉴',
 '萨卡兹的无终奇语/深入探索','萨卡兹的无终奇语/讲述者列表','萨卡兹的无终奇语/诡意行商',
 '萨卡兹的无终奇语OST','关卡一览/活动关卡',
]
def job(title):
    safe=title.replace('/','__')
    wt=fetch(title)
    if wt is not None:
        (ROOT/'raw/templates'/f'{safe}.wiki').write_text(wt,encoding='utf-8')
    html=fetch_html(title)
    if html is not None:
        (ROOT/'raw/html'/f'{safe}.html').write_text(html,encoding='utf-8')
    return title, len(wt or ''), len(html or '')
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
    for r in ex.map(job,pages):
        print(r)
