import urllib.request, urllib.parse, json, sys, time, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RAW=ROOT/"raw"; RAW.mkdir(exist_ok=True)
(RAW/"html").mkdir(exist_ok=True)
HDRS={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36","Accept":"application/json, text/plain, */*","Accept-Language":"zh-CN,zh;q=0.9,en;q=0.8","Referer":"https://prts.wiki/"}
def api(params):
    params=dict(params); params.update({"format":"json","formatversion":"2"})
    url="https://prts.wiki/api.php?"+urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            req=urllib.request.Request(url,headers=HDRS)
            with urllib.request.urlopen(req,timeout=90) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            print("retry",attempt,e,file=sys.stderr); time.sleep(2+attempt*2)
    raise RuntimeError("failed "+url)
def safe(title):
    return re.sub(r'[^\w\u4e00-\u9fff.-]+','_',title.replace('/','__'))
def fetch(title, html=False, out=None):
    p={"action":"parse","page":title,"prop":"wikitext|displaytitle" if not html else "wikitext|text|displaytitle","redirects":"1"}
    d=api(p)
    if "error" in d:
        print("ERROR",title,d["error"]); return None
    parse=d["parse"]
    wt=parse["wikitext"]
    fn=(out or RAW/(safe(title)+".wiki"))
    fn.write_text(wt,encoding="utf-8")
    if html:
        (RAW/"html"/(safe(title)+".html")).write_text(parse["text"],encoding="utf-8")
    return parse
if __name__=="__main__":
    titles=sys.argv[1:]
    for t in titles:
        p=fetch(t,html=True)
        if p: print(len(p["wikitext"]),"chars",t,"->",p.get("title"))
        time.sleep(0.5)
