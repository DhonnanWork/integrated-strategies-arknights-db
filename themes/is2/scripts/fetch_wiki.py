#!/usr/bin/env python3
"""Fetch PRTS Wiki pages (wikitext + rendered text) with polite headers and caching.

Usage: python3 fetch_wiki.py [--force] "Page Title" ...
Saves raw/<safe>.wiki and raw/<safe>.html, plus raw/_index.json metadata.
"""
import json, re, sys, time, urllib.request, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
RAW.mkdir(parents=True, exist_ok=True)
HDRS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json,text/plain,*/*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Referer": "https://prts.wiki/",
}
FORCE = "--force" in sys.argv


def safe_name(title: str) -> str:
    return re.sub(r'[\\/:*?"<>|\s]+', "_", title)


def api(params, retries=4):
    params = dict(params, format="json", formatversion="2")
    url = "https://prts.wiki/api.php?" + urllib.parse.urlencode(params)
    last = None
    for a in range(retries):
        try:
            req = urllib.request.Request(url, headers=HDRS)
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            last = e
            time.sleep(1.5 * (a + 1))
    raise RuntimeError(f"API failed for {params}: {last}")


def fetch_page(title: str, force=False):
    fn = RAW / (safe_name(title) + ".wiki")
    if fn.exists() and not force:
        return json.loads(fn.with_suffix(".meta.json").read_text()) if fn.with_suffix(".meta.json").exists() else {"title": title}
    r = api({"action": "parse", "page": title, "prop": "wikitext|text|displaytitle|revid", "redirects": "1"})
    if "error" in r:
        return {"title": title, "error": r["error"]}
    p = r["parse"]
    wt = p.get("wikitext", "")
    html = p.get("text", "")
    meta = {"title": p.get("title", title), "requested": title, "revid": p.get("revid"), "wikitext_len": len(wt), "html_len": len(html),
            "url": "https://prts.wiki/w/" + urllib.parse.quote(p.get("title", title).replace(" ", "_"))}
    fn.write_text(wt, encoding="utf-8")
    fn.with_suffix(".html").write_text(html, encoding="utf-8")
    fn.with_suffix(".meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return meta


def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    index = {}
    idx_path = RAW / "_index.json"
    if idx_path.exists():
        index = json.loads(idx_path.read_text(encoding="utf-8"))
    for i, title in enumerate(args):
        meta = fetch_page(title, FORCE)
        index[title] = meta
        print(title, "->", meta.get("wikitext_len", meta.get("error")))
        idx_path.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
        if i + 1 < len(args):
            time.sleep(0.4)


if __name__ == "__main__":
    main()
