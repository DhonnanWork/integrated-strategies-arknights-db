#!/usr/bin/env python3
"""Download item icons and stage maps for the IS7 database.

- collectible icons: torappu.prts.wiki/assets/roguelike_topic_itempic/{iconId}.png
- part icons: same path using part id
- stage maps: torappu.prts.wiki/assets/map_preview/{stage_id}.png -> resized JPEG
- ending CGs: media.prts.wiki thumbs for Avg_pic_rogue_6_41/42/43/48

Writes assets/images/manifest.json. Safe to re-run (skips existing files unless --force).
"""
import concurrent.futures
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "json"
IMG = ROOT / "assets" / "images"
HDRS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Referer": "https://prts.wiki/",
}
FORCE = "--force" in sys.argv

for sub in ("collectibles", "parts", "stages", "endings"):
    (IMG / sub).mkdir(parents=True, exist_ok=True)


def download(url, dest, retries=4, timeout=60):
    if dest.exists() and dest.stat().st_size > 100 and not FORCE:
        return True, "cached"
    last = ""
    for a in range(retries):
        try:
            req = urllib.request.Request(url, headers=HDRS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            if len(data) < 100:
                last = f"too small ({len(data)})"
            else:
                dest.write_bytes(data)
                return True, "ok"
        except Exception as e:
            last = str(e)
            time.sleep(1 + a)
    return False, last


def make_jpeg(src_png, dest_jpg, max_w=900, quality=82):
    try:
        from PIL import Image
        im = Image.open(src_png).convert("RGB")
        if im.width > max_w:
            h = round(im.height * max_w / im.width)
            im = im.resize((max_w, h), Image.LANCZOS)
        im.save(dest_jpg, "JPEG", quality=quality, optimize=True)
        return True
    except Exception as e:
        print("resize failed", src_png, e)
        return False


def main():
    cols = json.loads((DATA / "collectibles.json").read_text(encoding="utf-8"))
    parts = json.loads((DATA / "parts.json").read_text(encoding="utf-8"))
    stages = json.loads((DATA / "stages.json").read_text(encoding="utf-8"))
    endings = json.loads((DATA / "endings.json").read_text(encoding="utf-8"))
    manifest = []

    # --- items (icons) ---
    tasks = []
    for c in cols:
        icon = c.get("iconId") or ""
        fn = f"{c['id']}.png"
        url = f"https://torappu.prts.wiki/assets/roguelike_topic_itempic/{icon}.png"
        tasks.append(("collectible", c["id"], c["name"], IMG / "collectibles" / fn, url, None))
    for p in parts:
        fn = f"{p['id']}.png"
        url = f"https://torappu.prts.wiki/assets/roguelike_topic_itempic/{p['id']}.png"
        tasks.append(("part", p["id"], p["name"], IMG / "parts" / fn, url, None))

    # --- ending CGs ---
    ending_imgs = {
        1: "https://media.prts.wiki/thumb/1/19/Avg_pic_rogue_6_41.png/900px-Avg_pic_rogue_6_41.png",
        2: "https://media.prts.wiki/thumb/d/d8/Avg_pic_rogue_6_42.png/900px-Avg_pic_rogue_6_42.png",
        3: "https://media.prts.wiki/thumb/e/ea/Avg_pic_rogue_6_43.png/900px-Avg_pic_rogue_6_43.png",
        4: "https://media.prts.wiki/thumb/4/4b/Avg_pic_rogue_6_48.png/900px-Avg_pic_rogue_6_48.png",
    }
    for e in endings:
        if e["id"] in ending_imgs:
            tasks.append(("ending", str(e["id"]), e["name"], IMG / "endings" / f"ending_{e['id']}.jpg", ending_imgs[e["id"]], "image"))

    # --- stage maps (download PNG temp, resize to jpg) ---
    stage_tasks = []
    for s in stages:
        sid = s.get("id") or ""
        if sid:
            url = f"https://torappu.prts.wiki/assets/map_preview/{sid}.png"
            stage_tasks.append(("stage", s["title"], s["name"], IMG / "stages" / f"{sid}.jpg", url, "map"))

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
        if mode == "image":
            ok, msg = download(url, dest)
            return (typ, ident, name, str(dest.relative_to(ROOT)), url, ok, msg)
        ok, msg = download(url, dest)
        return (typ, ident, name, str(dest.relative_to(ROOT)), url, ok, msg)

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        results = list(ex.map(worker, tasks + stage_tasks))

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
