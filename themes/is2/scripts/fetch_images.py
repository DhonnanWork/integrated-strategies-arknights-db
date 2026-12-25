#!/usr/bin/env python3
"""Download IS2 assets (collectible icons, stage maps, ending CGs, play/tactical/squad icons, illustrations).

Writes assets/images/manifest.json. Safe to re-run (skips existing files unless --force).
"""
import concurrent.futures
import io
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "json"
IMG = ROOT / "assets" / "images"
HDRS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Referer": "https://prts.wiki/",
}
API_HDRS = dict(HDRS, Accept="application/json,text/plain,*/*")
FORCE = "--force" in sys.argv
for sub in ("collectibles", "stages", "endings", "plays", "tactical", "squads", "illustrations"):
    (IMG / sub).mkdir(parents=True, exist_ok=True)


def download(url, dest, retries=4, timeout=90):
    if dest.exists() and dest.stat().st_size > 100 and not FORCE:
        return True, "cached"
    last = ""
    for a in range(retries):
        try:
            req = urllib.request.Request(url, headers=HDRS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
                ctype = r.headers.get("Content-Type", "")
            if len(data) < 100:
                last = f"too small ({len(data)})"
            elif "image" not in ctype and not url.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                last = f"bad content-type {ctype}"
            else:
                dest.write_bytes(data)
                return True, "ok"
        except Exception as e:
            last = str(e)
        time.sleep(1 + a)
    return False, last


def make_jpeg(src, dest, max_w=1000, quality=82):
    try:
        from PIL import Image
        im = Image.open(src).convert("RGB")
        if im.width > max_w:
            h = round(im.height * max_w / im.width)
            im = im.resize((max_w, h), Image.LANCZOS)
        im.save(dest, "JPEG", quality=quality, optimize=True)
        return True
    except Exception as e:
        print("resize failed", src, e)
        return False


def api_imageinfo(titles_with_prefix, width=None):
    """titles_with_prefix: list of File:... titles. Returns {title: {url, thumburl, ...}}."""
    out = {}
    for k in range(0, len(titles_with_prefix), 40):
        chunk = titles_with_prefix[k:k + 40]
        params = {"action": "query", "titles": "|".join(chunk), "prop": "imageinfo", "iiprop": "url|size|mime", "format": "json", "formatversion": "2"}
        if width:
            params["iiurlwidth"] = str(width)
        url = "https://prts.wiki/api.php?" + urllib.parse.urlencode(params)
        for a in range(4):
            try:
                req = urllib.request.Request(url, headers=API_HDRS)
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = json.loads(r.read().decode())
                for p in data.get("query", {}).get("pages", []):
                    ii = (p.get("imageinfo") or [{}])[0]
                    if ii.get("url"):
                        t = p["title"]
                        info_norm = {"url": ii.get("url"), "thumburl": ii.get("thumburl"), "width": ii.get("width"), "height": ii.get("height"), "mime": ii.get("mime"), "descriptionurl": ii.get("descriptionurl")}
                        out[t] = info_norm
                        out[t.replace("文件:", "File:", 1)] = info_norm
                for nmap in data.get("query", {}).get("normalized", []):
                    fr, to = nmap.get("from"), nmap.get("to")
                    if fr and out.get(fr) is None and out.get(to):
                        out[fr] = out[to]
                    if fr and out.get(fr) is None and out.get(to.replace("文件:", "File:", 1)):
                        out[fr] = out[to.replace("文件:", "File:", 1)]
                break
            except Exception as e:
                if a == 3:
                    print("imageinfo failed", e)
                time.sleep(1 + a)
        time.sleep(0.2)
    return out


def main():
    cols = json.loads((DATA / "collectibles.json").read_text(encoding="utf-8"))
    stages = json.loads((DATA / "stages.json").read_text(encoding="utf-8"))
    endings = json.loads((DATA / "endings.json").read_text(encoding="utf-8"))
    plays = json.loads((DATA / "plays.json").read_text(encoding="utf-8"))
    tactical = json.loads((DATA / "tactical_items.json").read_text(encoding="utf-8"))
    squads = json.loads((DATA / "squads.json").read_text(encoding="utf-8"))
    illus = json.loads((DATA / "illustrations.json").read_text(encoding="utf-8"))

    # ---- API-resolved media URLs ----
    file_titles = []
    for e in endings:
        file_titles.append("File:" + e["image_file"])
    for p in plays:
        file_titles.append("File:" + p["icon_file"])
    for t in tactical:
        file_titles.append("File:" + t["icon_file"])
        file_titles.append("File:" + t["device_icon_file"])
    for sd in squads:
        file_titles.append("File:" + sd["icon_file"])
    for il in illus:
        file_titles.append("File:" + il["image_file"])
    file_titles = list(dict.fromkeys(file_titles))
    info = api_imageinfo(file_titles, width=640)
    print("imageinfo resolved", len(info), "/", len(file_titles))

    tasks = []
    # collectible icons (torappu CDN direct)
    for c in cols:
        icon = c.get("iconId") or ""
        url = f"https://torappu.prts.wiki/assets/roguelike_topic_itempic/{icon}.png"
        tasks.append(("collectible", c["id"], c["name"], IMG / "collectibles" / f"{c['id']}.png", url, None))
    # stage maps (torappu CDN direct; convert to jpg)
    for s in stages:
        sid = s.get("id") or ""
        if sid:
            url = f"https://torappu.prts.wiki/assets/map_preview/{sid}.png"
            tasks.append(("stage", sid, s["title"], IMG / "stages" / f"{sid}.jpg", url, "map"))
    # endings (resize to 900)
    for e in endings:
        ii = info.get("File:" + e["image_file"], {})
        if ii.get("url"):
            tasks.append(("ending", str(e["id"]), e["name_cn"], IMG / "endings" / f"ending_{e['id']}.jpg", ii["url"], "ending"))
    # plays
    for p in plays:
        ii = info.get("File:" + p["icon_file"], {})
        if ii.get("url"):
            tasks.append(("play", f"play_{p['index']}", p["name_cn"], IMG / "plays" / f"play_{p['index']}.png", ii["url"], None))
    # tactical items (item icon + device icon)
    for t in tactical:
        ii = info.get("File:" + t["icon_file"], {})
        if ii.get("url"):
            tasks.append(("tactical", f"tactical_{t['id']}", t["name"], IMG / "tactical" / f"tactical_{t['id']}.png", ii["url"], None))
        di = info.get("File:" + t["device_icon_file"], {})
        if di.get("url"):
            tasks.append(("tactical_device", f"device_{t['id']}", t.get("device", t["name"]), IMG / "tactical" / f"device_{t['id']}.png", di["url"], None))
    # squads
    for sd in squads:
        ii = info.get("File:" + sd["icon_file"], {})
        if ii.get("url"):
            tasks.append(("squad", str(sd["id"]), sd["name"], IMG / "squads" / f"squad_{sd['id']}.png", ii["url"], None))
    # illustrations (compact width 480)
    for il in illus:
        ii = info.get("File:" + il["image_file"], {})
        u = ii.get("thumburl") or ii.get("url")
        if u:
            tasks.append(("illustration", str(il["id"]), il["title"], IMG / "illustrations" / f"ill_{il['id']:02d}.png", u, None))

    def worker(t):
        typ, ident, name, dest, url, mode = t
        if mode == "map":
            tmp = dest.with_suffix(".tmp.png")
            ok, msg = download(url, tmp)
            if not ok:
                return (typ, ident, name, str(dest.relative_to(ROOT)), url, False, msg)
            if make_jpeg(tmp, dest, 1000, 82):
                try:
                    tmp.unlink()
                except Exception:
                    pass
                return (typ, ident, name, str(dest.relative_to(ROOT)), url, True, "ok")
            return (typ, ident, name, str(dest.relative_to(ROOT)), url, False, "resize failed")
        if mode == "ending":
            tmp = dest.with_suffix(".tmp.png")
            ok, msg = download(url, tmp)
            if not ok:
                return (typ, ident, name, str(dest.relative_to(ROOT)), url, False, msg)
            if make_jpeg(tmp, dest, 900, 84):
                try:
                    tmp.unlink()
                except Exception:
                    pass
                return (typ, ident, name, str(dest.relative_to(ROOT)), url, True, "ok")
            return (typ, ident, name, str(dest.relative_to(ROOT)), url, False, "resize failed")
        ok, msg = download(url, dest)
        return (typ, ident, name, str(dest.relative_to(ROOT)), url, ok, msg)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(worker, tasks))

    manifest = []
    ok_n = 0
    fail = []
    for typ, ident, name, path, url, ok, msg in results:
        manifest.append({"type": typ, "id": ident, "name": name, "path": path, "source_url": url, "ok": ok, "message": msg})
        if ok:
            ok_n += 1
        else:
            fail.append((typ, ident, name, msg))
    (IMG / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"downloaded/available: {ok_n}/{len(results)}; failed: {len(fail)}")
    for x in fail[:30]:
        print("FAIL", x)
    from collections import Counter
    print(Counter((m["type"], m["ok"]) for m in manifest))


if __name__ == "__main__":
    main()
