#!/usr/bin/env python3
"""Build the unified Integrated Strategies Arknights DB (IS2-IS7).

Reads per-theme data from themes/isN/data/json and themes/isN/assets/images/manifest.json,
normalizes the common entities, and writes:

- data/integrated_strategies.db  (SQLite, all themes)
- data/json/*.json               (unified exports)
- data/csv/*.csv                 (unified spreadsheets)
- docs/gallery.html              (searchable visual gallery, all themes)
- docs/themes_overview.md        (counts and links)

Per-theme original datasets stay untouched in themes/isN/.
"""
from __future__ import annotations

import ast
import csv
import html
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = ROOT / "themes"
DATA = ROOT / "data"
JSOND = DATA / "json"
CSVD = DATA / "csv"
DOCS = ROOT / "docs"
for d in (JSOND, CSVD, DOCS):
    d.mkdir(parents=True, exist_ok=True)

THEME_IDS = ["is2", "is3", "is4", "is5", "is6", "is7"]
CORE_FILES = {"events", "collectibles", "stages", "endings", "meta"}


def load_json(path: Path, default=None):
    if not path.exists():
        return default if default is not None else []
    return json.loads(path.read_text(encoding="utf-8"))


def norm_list_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return ",".join(str(x) for x in value)
    if isinstance(value, str):
        s = value.strip()
        if s.startswith("[") and s.endswith("]"):
            try:
                v = ast.literal_eval(s)
                if isinstance(v, (list, tuple)):
                    return ",".join(str(x) for x in v)
            except Exception:
                pass
        return s
    return str(value)


def norm_notes(value) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        s = value.strip()
        if not s or s == "[]":
            return []
        try:
            v = json.loads(s)
            if isinstance(v, list):
                return v
        except Exception:
            try:
                v = ast.literal_eval(s)
                if isinstance(v, list):
                    return v
            except Exception:
                pass
        return [s]
    return [str(value)]


def str_or_empty(v):
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return str(v)


def load_manifest(tid: str):
    raw = load_json(THEMES_DIR / tid / "assets" / "images" / "manifest.json", [])
    entries = []
    for m in raw:
        p = m.get("path") or ""
        entries.append({
            "theme": tid,
            "type": m.get("type", ""),
            "id": str(m.get("id", "")),
            "name": m.get("name", ""),
            "path": f"themes/{tid}/{p}" if p else "",
            "source_url": m.get("source_url", ""),
            "ok": 1 if m.get("ok") else 0,
            "message": m.get("message", ""),
        })
    return entries


def theme_meta(tid: str):
    m = load_json(THEMES_DIR / tid / "data" / "json" / "meta.json", {})
    if tid == "is2":
        out = {
            "abbrev": "IS2", "name_cn": m.get("theme", ""), "name_en": m.get("theme_en", ""),
            "subtitle": m.get("subtitle", ""), "cn_release": m.get("release_cn", ""),
            "cn_end": m.get("end_cn", ""), "unlock": m.get("unlock", ""),
            "status": m.get("status", ""), "prts_url": "https://prts.wiki/w/傀影与猩红孤钻",
            "sources": m.get("source_urls", []), "notes": m.get("notes", ""),
        }
    elif tid == "is3":
        out = {
            "abbrev": "IS3", "name_cn": m.get("theme_cn", ""), "name_en": m.get("theme_en", ""),
            "subtitle": m.get("subtitle", ""), "cn_release": m.get("cn_release", ""),
            "cn_end": m.get("cn_end", ""), "final_update_cn": m.get("final_update_cn", ""),
            "unlock": m.get("unlock", ""), "status": "已完结（CN）",
            "prts_url": m.get("prts_url", ""), "sources": m.get("sources", []),
            "notes": m.get("notes", ""),
        }
    elif tid == "is4":
        t = m.get("theme", {}) or {}
        out = {
            "abbrev": "IS4", "name_cn": t.get("name_cn", ""), "name_en": t.get("name_en", ""),
            "subtitle": t.get("subtitle", ""), "cn_release": t.get("start", ""),
            "cn_end": t.get("end", ""), "unlock": t.get("unlock", ""),
            "status": "已完结（CN）", "prts_url": "https://prts.wiki/w/探索者的银凇止境",
            "sources": m.get("sources", []), "notes": "",
        }
    elif tid == "is5":
        out = {
            "abbrev": "IS5", "name_cn": m.get("name_cn", ""), "name_en": m.get("name_en", ""),
            "subtitle": m.get("subtitle_en", ""), "cn_release": m.get("release_cn", ""),
            "cn_end": "", "final_update_cn": m.get("final_update_cn", ""),
            "unlock": m.get("unlock_condition", ""), "status": m.get("status", ""),
            "prts_url": m.get("prts_url", ""), "sources": m.get("sources", []),
            "notes": "",
        }
    elif tid == "is6":
        out = {
            "abbrev": "IS6", "name_cn": m.get("theme_cn", ""), "name_en": m.get("theme_en", ""),
            "subtitle": m.get("theme_en_wiki_subtitle", ""), "cn_release": m.get("cn_release", ""),
            "cn_end": m.get("cn_end", ""), "unlock": m.get("unlock", ""),
            "status": "已完结（CN）", "prts_url": "https://prts.wiki/w/岁的界园志异",
            "sources": m.get("sources", []), "notes": m.get("notes", ""),
        }
    else:  # is7
        out = {
            "abbrev": "IS7", "name_cn": m.get("theme_cn", ""),
            "name_en": m.get("theme_en", ""), "subtitle": "",
            "cn_release": m.get("cn_release", ""), "cn_end": m.get("cn_end", ""),
            "global_release": m.get("global_release", ""),
            "unlock": m.get("unlock", ""), "status": "运行中",
            "prts_url": m.get("prts_url", ""), "sources": m.get("developer_sources", []),
            "notes": m.get("notes", ""),
        }
    out.update({
        "id": tid,
        "cn_release_source": "PRTS Wiki" if out.get("cn_release") else "",
        "global_release_source": "Gamermir" if out.get("global_release") else "",
        "docs_dir": f"themes/{tid}/docs",
        "data_dir": f"themes/{tid}/data",
        "gallery": "docs/gallery.html",
        "prts_wiki": "https://prts.wiki",
    })
    return out


def normalize_opt(o: dict, scope: str = "initial"):
    result = o.get("result") or o.get("desc") or o.get("result_raw") or ""
    dest = o.get("dest", "")
    if dest is None:
        dest = ""
    return {
        "label": o.get("label", ""),
        "result": result,
        "extra": o.get("extra", "") or "",
        "dest": str(dest),
        "mode": o.get("mode") or o.get("type") or "",
        "icon": o.get("icon", "") or "",
        "requirement": o.get("requirement", "") or "",
        "scope": scope,
        "raw": o,
    }


def normalize_events(tid: str, rows: list):
    out = []
    for e in rows:
        opts = [normalize_opt(o) for o in (e.get("options") or []) if isinstance(o, dict)]
        outcomes = e.get("outcomes") if isinstance(e.get("outcomes"), list) else []
        outcome_opts = []
        for oc in outcomes:
            if not isinstance(oc, dict):
                continue
            label = oc.get("scene") or oc.get("label") or oc.get("scene_type") or oc.get("id") or oc.get("title") or "outcome"
            for oo in oc.get("options") or []:
                if isinstance(oo, dict):
                    o = normalize_opt(oo, scope=str(label))
                    outcome_opts.append(o)
        core = {"key", "title", "type", "floors", "description", "notes", "options", "outcomes", "scenes"}
        extra = {k: v for k, v in e.items() if k not in core}
        out.append({
            "theme": tid,
            "event_key": str(e.get("key", "")),
            "title": e.get("title", ""),
            "type": e.get("type", "") or "",
            "floors": norm_list_text(e.get("floors")),
            "description": e.get("description", "") or "",
            "notes": norm_notes(e.get("notes")),
            "options": opts,
            "outcome_options": outcome_opts,
            "outcomes": outcomes,
            "scenes": e.get("scenes") if isinstance(e.get("scenes"), list) else [],
            "extra": extra,
        })
    return out


def normalize_collectibles(tid: str, rows: list, img_lookup: dict):
    out = []
    for c in rows:
        cid = str(c.get("id", c.get("no", "")))
        core = {"id", "no", "name", "rarity", "price", "category", "group", "section", "series_cn",
                "effect", "description", "condition", "acquisition", "badges", "badge", "image_path",
                "image_url", "raw"}
        man = img_lookup.get(("collectible", cid), {})
        badges = c.get("badges")
        if badges is None:
            badges = [c["badge"]] if c.get("badge") else []
        extra = {k: v for k, v in c.items() if k not in core}
        out.append({
            "theme": tid,
            "id": cid,
            "name": c.get("name", ""),
            "rarity": str_or_empty(c.get("rarity")),
            "price": str_or_empty(c.get("price")),
            "category": c.get("category") or c.get("group") or c.get("section") or c.get("series_cn") or "",
            "effect": c.get("effect", "") or "",
            "description": c.get("description", "") or "",
            "condition": c.get("condition", "") or "",
            "acquisition": c.get("acquisition", "") or "",
            "badges": badges if isinstance(badges, list) else ([badges] if badges else []),
            "image_path": man.get("path", ""),
            "image_url": man.get("source_url") or c.get("image_url", ""),
            "extra": extra,
        })
    return out


def normalize_stages(tid: str, rows: list, img_lookup: dict):
    stages = []
    enemies_rows = []
    enemy_set = {}
    for s in rows:
        n = s.get("normal") if isinstance(s.get("normal"), dict) else {}
        title = s.get("title") or (f"{s.get('code', '')} {s.get('name', '')}".strip())

        def pick(k):
            v = s.get(k)
            if v in (None, ""):
                v = n.get(k)
            return "" if v is None else v

        emergency = s.get("emergency")
        if isinstance(emergency, dict):
            emergency = [emergency]
        elif not isinstance(emergency, list):
            emergency = []
        devices = s.get("devices") if isinstance(s.get("devices"), list) else []
        desc = pick("desc")
        intel = s.get("intel") if s.get("intel") not in (None, "") else n.get("intel", "")
        dlc = s.get("dlc") or s.get("expansion") or s.get("dlc_label") or ""
        man = img_lookup.get(("stage", str(s.get("id", "")))) or img_lookup.get(("stage", title)) or {}
        sid = str(s.get("id", ""))
        core = {"title", "id", "name", "code", "category", "floor", "dlc", "expansion", "dlc_label",
                "difficulty", "deploy_limit", "initial_cost", "cost_limit", "life_points", "enemy_count",
                "map_size", "min_time", "desc", "intel", "devices", "emergency", "enemies", "normal",
                "image_path", "image_url", "raw", "source_url", "source_page"}
        stage_extra = {k: v for k, v in s.items() if k not in core}
        if n:
            stage_extra["normal"] = n
        stage = {
            "theme": tid,
            "title": title,
            "id": sid,
            "name": s.get("name", "") or "",
            "code": s.get("code", "") or "",
            "category": s.get("category", "") or "",
            "floor": str_or_empty(s.get("floor", "")),
            "dlc": str_or_empty(dlc),
            "difficulty": str_or_empty(pick("difficulty")),
            "deploy_limit": str_or_empty(pick("deploy_limit")),
            "initial_cost": str_or_empty(pick("initial_cost")),
            "cost_limit": str_or_empty(pick("cost_limit")),
            "life_points": str_or_empty(pick("life_points")),
            "enemy_count": str_or_empty(pick("enemy_count")),
            "map_size": str_or_empty(pick("map_size")),
            "min_time": str_or_empty(pick("min_time")),
            "desc": str_or_empty(desc),
            "intel": str_or_empty(intel),
            "devices": devices,
            "emergency": emergency,
            "enemies": [],
            "image_path": man.get("path", "") or s.get("image_path", ""),
            "image_url": man.get("source_url") or s.get("image_url", ""),
            "extra": stage_extra,
        }
        for e in s.get("enemies") or []:
            if not isinstance(e, dict):
                continue
            ecore = {"name", "display_name", "count", "min_count", "level"}
            extra = {k: v for k, v in e.items() if k not in ecore}
            en = {
                "theme": tid,
                "stage": title,
                "enemy": e.get("name", ""),
                "display_name": e.get("display_name", "") or "",
                "count": str_or_empty(e.get("count", "")),
                "min_count": str_or_empty(e.get("min_count", "")),
                "level": str_or_empty(e.get("level", "")),
                "extra": extra,
            }
            stage["enemies"].append(en)
            enemies_rows.append(en)
            info = enemy_set.setdefault(en["enemy"], {"name": en["enemy"], "stages": [], "max_count": None, "min_occurs": []})
            info["stages"].append(title)
            try:
                c = int(float(en["count"])) if en["count"] not in ("", None) else None
                if c is not None:
                    info["max_count"] = c if info["max_count"] is None else max(info["max_count"], c)
            except Exception:
                pass
            if en["min_count"]:
                info["min_occurs"].append({"stage": title, "min": en["min_count"]})
        stages.append(stage)
    return stages, enemies_rows, sorted(enemy_set.values(), key=lambda x: x["name"])


def normalize_endings(tid: str, rows: list, img_lookup: dict):
    out = []
    for e in rows:
        eid = e.get("id")
        man = img_lookup.get(("ending", str(eid)), {})
        steps = e.get("unlock_steps") or []
        if not isinstance(steps, list):
            steps = [steps]
        steps = [x.get("text") if isinstance(x, dict) and x.get("text") else (json.dumps(x, ensure_ascii=False) if isinstance(x, dict) else str(x)) for x in steps]
        key_cols = e.get("key_collectibles") or []
        if not isinstance(key_cols, list):
            key_cols = [key_cols] if key_cols else []
        key_cols = [x if isinstance(x, str) else str(x) for x in key_cols]
        name = e.get("name") or e.get("name_cn") or e.get("title_cn") or ""
        name_en = e.get("name_en") or e.get("title_en") or ""
        function = e.get("function") or e.get("key") or e.get("code") or ""
        if tid == "is4":
            boss = e.get("boss_name", "")
            stages = [x for x in (e.get("boss_stage"), e.get("boss_stage_alt")) if x]
            if stages:
                boss = f"{boss} ({' / '.join(stages)})" if boss else " / ".join(stages)
        elif tid == "is3":
            boss = e.get("boss", "")
            if e.get("boss_stage") and e.get("boss_stage") not in boss:
                boss = f"{boss} ({e.get('boss_stage')})"
        else:
            boss = e.get("boss", "") or ""
        terminal = e.get("terminal_text") or e.get("tagline") or e.get("flavor") or e.get("summary") or e.get("condition", "") or ""
        core = {"id", "name", "name_cn", "title_cn", "name_en", "title_en", "function", "key", "code",
                "boss", "boss_name", "boss_stage", "boss_stage_alt", "boss_stages", "boss_enemy",
                "condition", "unlock_steps", "terminal_text", "tagline", "flavor", "summary", "quote",
                "key_collectibles", "prts_url", "image_path", "image_url", "raw"}
        extra = {k: v for k, v in e.items() if k not in core}
        out.append({
            "theme": tid,
            "id": eid,
            "name": name,
            "name_en": name_en,
            "function": function,
            "boss": str_or_empty(boss),
            "condition": str_or_empty(e.get("condition", "")),
            "unlock_steps": steps,
            "terminal_text": str_or_empty(terminal),
            "key_collectibles": key_cols,
            "prts_url": e.get("prts_url") or e.get("source_url") or "",
            "image_path": man.get("path", "") or e.get("image_path", ""),
            "image_url": man.get("source_url") or e.get("image_url", ""),
            "extra": extra,
        })
    return out


def write_json(name, obj):
    (JSOND / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def write_csv(name, rows, fieldnames):
    with (CSVD / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def main():
    themes = []
    all_events, all_options, all_cols, all_stages, all_stage_enemies = [], [], [], [], []
    all_endings, all_images, all_enemies, theme_data = [], [], [], []

    for tid in THEME_IDS:
        base = THEMES_DIR / tid
        if not base.exists():
            print("skip missing theme", tid)
            continue
        meta = theme_meta(tid)
        manifest = load_manifest(tid)
        img_lookup = {}
        for m in manifest:
            img_lookup[(m["type"], m["id"])] = m
            # also index by name for stage fallback
            if m["type"] == "stage" and m["name"]:
                img_lookup.setdefault(("stage", m["name"]), m)
        events = normalize_events(tid, load_json(base / "data/json/events.json", []))
        collectibles = normalize_collectibles(tid, load_json(base / "data/json/collectibles.json", []), img_lookup)
        stages, stage_enemies, enemies = normalize_stages(tid, load_json(base / "data/json/stages.json", []), img_lookup)
        endings = normalize_endings(tid, load_json(base / "data/json/endings.json", []), img_lookup)

        # theme-specific extra datasets
        for f in sorted((base / "data/json").glob("*.json")):
            if f.stem in CORE_FILES:
                continue
            theme_data.append({"theme": tid, "kind": f.stem, "data": load_json(f, [])})

        counts = {
            "events": len(events),
            "event_options": sum(len(e["options"]) + len(e["outcome_options"]) for e in events),
            "collectibles": len(collectibles),
            "stages": len(stages),
            "stage_enemies": len(stage_enemies),
            "unique_enemies": len(enemies),
            "endings": len(endings),
            "images": len([m for m in manifest if m.get("path")]),
            "images_ok": len([m for m in manifest if m.get("ok")]),
            "extra_datasets": sorted({d["kind"] for d in theme_data if d["theme"] == tid}),
        }
        meta["counts"] = counts
        themes.append(meta)
        all_events.extend(events)
        for e in events:
            for i, o in enumerate(e["options"] + e["outcome_options"], 1):
                all_options.append({
                    "theme": tid, "event_key": e["event_key"], "event_title": e["title"], "idx": i,
                    "scope": o["scope"], "label": o["label"], "result": o["result"], "extra": o["extra"],
                    "dest": o["dest"], "mode": o["mode"], "icon": o["icon"], "requirement": o["requirement"],
                })
        all_cols.extend(collectibles)
        all_stages.extend(stages)
        all_stage_enemies.extend(stage_enemies)
        all_endings.extend(endings)
        all_enemies.append({"theme": tid, "enemies": enemies})
        all_images.extend(manifest)

    # JSON exports
    write_json("themes.json", themes)
    write_json("events.json", all_events)
    write_json("collectibles.json", all_cols)
    write_json("stages.json", all_stages)
    write_json("endings.json", all_endings)
    write_json("images.json", all_images)
    write_json("enemies.json", all_enemies)

    # CSV exports
    write_csv("themes.csv", [{
        "theme": t["id"], "abbrev": t["abbrev"], "name_cn": t["name_cn"], "name_en": t["name_en"],
        "cn_release": t.get("cn_release", ""), "cn_release_source": t.get("cn_release_source", ""),
        "global_release": t.get("global_release", ""), "global_release_source": t.get("global_release_source", ""),
        "cn_end": t.get("cn_end", ""), "unlock": t.get("unlock", ""), "prts_url": t.get("prts_url", ""),
        "events": t["counts"]["events"], "collectibles": t["counts"]["collectibles"],
        "stages": t["counts"]["stages"], "endings": t["counts"]["endings"], "images": t["counts"]["images"],
    } for t in themes], ["theme", "abbrev", "name_cn", "name_en", "cn_release", "cn_release_source",
                         "global_release", "global_release_source", "cn_end", "unlock", "prts_url",
                         "events", "collectibles", "stages", "endings", "images"])
    write_csv("events.csv", [{
        "theme": e["theme"], "event_key": e["event_key"], "title": e["title"], "type": e["type"],
        "floors": e["floors"], "description": e["description"], "notes": " / ".join(map(str, e["notes"])),
        "options": len(e["options"]), "outcomes": len(e["outcomes"]),
    } for e in all_events], ["theme", "event_key", "title", "type", "floors", "description", "notes", "options", "outcomes"])
    write_csv("event_options.csv", all_options, ["theme", "event_key", "event_title", "idx", "scope", "label",
                                                 "result", "extra", "dest", "mode", "icon", "requirement"])
    write_csv("collectibles.csv", [{
        "theme": c["theme"], "id": c["id"], "name": c["name"], "rarity": c["rarity"], "price": c["price"],
        "category": c["category"], "effect": c["effect"], "description": c["description"],
        "condition": c["condition"], "acquisition": c["acquisition"], "badges": ", ".join(map(str, c["badges"])),
        "image_path": c["image_path"], "image_url": c["image_url"],
    } for c in all_cols], ["theme", "id", "name", "rarity", "price", "category", "effect", "description",
                            "condition", "acquisition", "badges", "image_path", "image_url"])
    write_csv("stages.csv", [{
        "theme": s["theme"], "title": s["title"], "id": s["id"], "name": s["name"], "code": s["code"],
        "category": s["category"], "floor": s["floor"], "dlc": s["dlc"], "difficulty": s["difficulty"],
        "deploy_limit": s["deploy_limit"], "initial_cost": s["initial_cost"], "cost_limit": s["cost_limit"],
        "life_points": s["life_points"], "enemy_count": s["enemy_count"], "map_size": s["map_size"],
        "min_time": s["min_time"], "desc": s["desc"], "intel": s["intel"],
        "forbidden": "1" if s["extra"].get("missing_source_page") else "",
        "image_path": s["image_path"], "image_url": s["image_url"],
    } for s in all_stages], ["theme", "title", "id", "name", "code", "category", "floor", "dlc",
                              "difficulty", "deploy_limit", "initial_cost", "cost_limit", "life_points",
                              "enemy_count", "map_size", "min_time", "desc", "intel", "forbidden",
                              "image_path", "image_url"])
    write_csv("stage_enemies.csv", all_stage_enemies, ["theme", "stage", "enemy", "display_name", "count",
                                                       "min_count", "level"])
    write_csv("endings.csv", [{
        "theme": e["theme"], "id": e["id"], "name": e["name"], "name_en": e["name_en"],
        "function": e["function"], "boss": e["boss"], "condition": e["condition"],
        "key_collectibles": ", ".join(map(str, e["key_collectibles"])), "prts_url": e["prts_url"],
        "image_path": e["image_path"], "image_url": e["image_url"],
    } for e in all_endings], ["theme", "id", "name", "name_en", "function", "boss", "condition",
                               "key_collectibles", "prts_url", "image_path", "image_url"])
    write_csv("images.csv", all_images, ["theme", "type", "id", "name", "path", "source_url", "ok", "message"])

    # ------------------------------------------------------------------
    # SQLite
    # ------------------------------------------------------------------
    db_path = DATA / "integrated_strategies.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.executescript("""
CREATE TABLE themes (
  id TEXT PRIMARY KEY, abbrev TEXT, name_cn TEXT, name_en TEXT, subtitle TEXT,
  cn_release TEXT, cn_release_source TEXT, global_release TEXT, global_release_source TEXT,
  cn_end TEXT, final_update_cn TEXT, unlock TEXT, status TEXT, prts_url TEXT,
  docs_dir TEXT, data_dir TEXT, counts_json TEXT, sources_json TEXT, notes TEXT
);
CREATE TABLE events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, theme TEXT, event_key TEXT, title TEXT, type TEXT,
  floors TEXT, description TEXT, notes_json TEXT, options_json TEXT, outcomes_json TEXT,
  scenes_json TEXT, extra_json TEXT
);
CREATE TABLE event_options (
  id INTEGER PRIMARY KEY AUTOINCREMENT, theme TEXT, event_key TEXT, event_title TEXT, idx INTEGER,
  scope TEXT, label TEXT, result TEXT, extra TEXT, dest TEXT, mode TEXT, icon TEXT, requirement TEXT
);
CREATE TABLE collectibles (
  id INTEGER PRIMARY KEY AUTOINCREMENT, theme TEXT, collectible_id TEXT, name TEXT, rarity TEXT,
  price TEXT, category TEXT, effect TEXT, description TEXT, condition TEXT, acquisition TEXT,
  badges_json TEXT, image_path TEXT, image_url TEXT, extra_json TEXT
);
CREATE TABLE stages (
  id INTEGER PRIMARY KEY AUTOINCREMENT, theme TEXT, title TEXT, stage_id TEXT, name TEXT, code TEXT,
  category TEXT, floor TEXT, dlc TEXT, difficulty TEXT, deploy_limit TEXT, initial_cost TEXT,
  cost_limit TEXT, life_points TEXT, enemy_count TEXT, map_size TEXT, min_time TEXT, desc TEXT,
  intel TEXT, devices_json TEXT, emergency_json TEXT, image_path TEXT, image_url TEXT, extra_json TEXT
);
CREATE TABLE stage_enemies (
  id INTEGER PRIMARY KEY AUTOINCREMENT, theme TEXT, stage TEXT, enemy TEXT, display_name TEXT,
  count TEXT, min_count TEXT, level TEXT, extra_json TEXT
);
CREATE TABLE endings (
  id INTEGER PRIMARY KEY AUTOINCREMENT, theme TEXT, ending_id TEXT, name TEXT, name_en TEXT,
  function TEXT, boss TEXT, condition TEXT, unlock_steps_json TEXT, terminal_text TEXT,
  key_collectibles_json TEXT, prts_url TEXT, image_path TEXT, image_url TEXT, extra_json TEXT
);
CREATE TABLE images (
  id INTEGER PRIMARY KEY AUTOINCREMENT, theme TEXT, entity_type TEXT, entity_id TEXT, name TEXT,
  path TEXT, source_url TEXT, ok INTEGER, message TEXT
);
CREATE TABLE theme_data (
  id INTEGER PRIMARY KEY AUTOINCREMENT, theme TEXT, kind TEXT, data_json TEXT
);
CREATE INDEX idx_events_theme ON events(theme);
CREATE INDEX idx_event_options_theme ON event_options(theme);
CREATE INDEX idx_collectibles_theme ON collectibles(theme);
CREATE INDEX idx_collectibles_name ON collectibles(name);
CREATE INDEX idx_stages_theme ON stages(theme);
CREATE INDEX idx_stage_enemies_theme ON stage_enemies(theme);
CREATE INDEX idx_endings_theme ON endings(theme);
CREATE INDEX idx_images_theme_type ON images(theme, entity_type);
CREATE INDEX idx_theme_data_theme ON theme_data(theme, kind);
""")
    for t in themes:
        cur.execute("INSERT INTO themes VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            t["id"], t["abbrev"], t["name_cn"], t["name_en"], t.get("subtitle", ""),
            t.get("cn_release", ""), t.get("cn_release_source", ""), t.get("global_release", ""),
            t.get("global_release_source", ""), t.get("cn_end", ""), t.get("final_update_cn", ""),
            t.get("unlock", ""), t.get("status", ""), t.get("prts_url", ""), t.get("docs_dir", ""),
            t.get("data_dir", ""), json.dumps(t.get("counts", {}), ensure_ascii=False),
            json.dumps(t.get("sources", []), ensure_ascii=False), str_or_empty(t.get("notes", "")),
        ))
    for e in all_events:
        cur.execute("""INSERT INTO events (theme,event_key,title,type,floors,description,notes_json,
                       options_json,outcomes_json,scenes_json,extra_json) VALUES (?,?,?,?,?,?,?,?,?,?,?)""", (
            e["theme"], e["event_key"], e["title"], e["type"], e["floors"], e["description"],
            json.dumps(e["notes"], ensure_ascii=False), json.dumps(e["options"], ensure_ascii=False),
            json.dumps(e["outcomes"], ensure_ascii=False), json.dumps(e["scenes"], ensure_ascii=False),
            json.dumps(e["extra"], ensure_ascii=False),
        ))
        for i, o in enumerate(e["options"] + e["outcome_options"], 1):
            cur.execute("""INSERT INTO event_options (theme,event_key,event_title,idx,scope,label,result,extra,dest,mode,icon,requirement)
                           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""", (
                e["theme"], e["event_key"], e["title"], i, o["scope"], o["label"], o["result"], o["extra"],
                o["dest"], o["mode"], o["icon"], o["requirement"],
            ))
    for c in all_cols:
        cur.execute("""INSERT INTO collectibles (theme,collectible_id,name,rarity,price,category,effect,description,
                       condition,acquisition,badges_json,image_path,image_url,extra_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
            c["theme"], c["id"], c["name"], c["rarity"], c["price"], c["category"], c["effect"],
            c["description"], c["condition"], c["acquisition"], json.dumps(c["badges"], ensure_ascii=False),
            c["image_path"], c["image_url"], json.dumps(c["extra"], ensure_ascii=False),
        ))
    for s in all_stages:
        cur.execute("""INSERT INTO stages (theme,title,stage_id,name,code,category,floor,dlc,difficulty,deploy_limit,
                       initial_cost,cost_limit,life_points,enemy_count,map_size,min_time,desc,intel,devices_json,
                       emergency_json,image_path,image_url,extra_json) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
            s["theme"], s["title"], s["id"], s["name"], s["code"], s["category"], s["floor"], s["dlc"],
            s["difficulty"], s["deploy_limit"], s["initial_cost"], s["cost_limit"], s["life_points"],
            s["enemy_count"], s["map_size"], s["min_time"], s["desc"], s["intel"],
            json.dumps(s["devices"], ensure_ascii=False), json.dumps(s["emergency"], ensure_ascii=False),
            s["image_path"], s["image_url"], json.dumps(s["extra"], ensure_ascii=False),
        ))
    for e in all_stage_enemies:
        cur.execute("""INSERT INTO stage_enemies (theme,stage,enemy,display_name,count,min_count,level,extra_json)
                       VALUES (?,?,?,?,?,?,?,?)""", (
            e["theme"], e["stage"], e["enemy"], e["display_name"], e["count"], e["min_count"],
            e["level"], json.dumps(e["extra"], ensure_ascii=False),
        ))
    for e in all_endings:
        cur.execute("""INSERT INTO endings (theme,ending_id,name,name_en,function,boss,condition,unlock_steps_json,
                       terminal_text,key_collectibles_json,prts_url,image_path,image_url,extra_json)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
            e["theme"], str_or_empty(e["id"]), e["name"], e["name_en"], e["function"], e["boss"],
            e["condition"], json.dumps(e["unlock_steps"], ensure_ascii=False), e["terminal_text"],
            json.dumps(e["key_collectibles"], ensure_ascii=False), e["prts_url"], e["image_path"],
            e["image_url"], json.dumps(e["extra"], ensure_ascii=False),
        ))
    for m in all_images:
        cur.execute("""INSERT INTO images (theme,entity_type,entity_id,name,path,source_url,ok,message)
                       VALUES (?,?,?,?,?,?,?,?)""", (
            m["theme"], m["type"], m["id"], m["name"], m["path"], m["source_url"], m["ok"], m["message"],
        ))
    for d in theme_data:
        cur.execute("INSERT INTO theme_data (theme,kind,data_json) VALUES (?,?,?)", (
            d["theme"], d["kind"], json.dumps(d["data"], ensure_ascii=False),
        ))
    con.commit()
    con.close()

    # ------------------------------------------------------------------
    # Unified gallery
    # ------------------------------------------------------------------
    theme_by_id = {t["id"]: t for t in themes}
    cards = []
    represented = set()      # used for extra manifest filtering
    represented_paths = set()
    for c in all_cols:
        if not c["image_path"]:
            continue
        represented.add((c["theme"], "collectible", c["id"]))
        represented_paths.add(c["image_path"])
        cards.append({
            "type": "collectible", "type_label": "Collectible", "theme": c["theme"],
            "name": c["name"], "id": f"IS{c['theme'][2:]} · {c['id']}", "img": "../" + c["image_path"],
            "meta": f"{theme_by_id[c['theme']]['name_cn']} · Rarity {c['rarity']} · {c['category'] or '—'}",
            "body": c["effect"],
            "extra": " / ".join(x for x in [c["acquisition"], ("条件: " + c["condition"]) if c["condition"] else ""] if x),
            "note": c["description"],
            "search": " ".join([theme_by_id[c["theme"]]["name_cn"], c["name"], c["effect"], c["description"], c["acquisition"], c["category"], c["id"]]),
        })
    for s in all_stages:
        if not s["image_path"]:
            continue
        represented.add((s["theme"], "stage", s["id"]))
        represented_paths.add(s["image_path"])
        cards.append({
            "type": "stage", "type_label": "Stage", "theme": s["theme"],
            "name": s["title"], "id": f"IS{s['theme'][2:]} · {s['id']}", "img": "../" + s["image_path"],
            "meta": f"{theme_by_id[s['theme']]['name_cn']} · Floor {s['floor'] or '—'} · {s['category']} · enemies {s['enemy_count']} · deploy {s['deploy_limit']}",
            "body": s["desc"],
            "extra": f"{s['map_size']} · min time {s['min_time']}",
            "note": "",
            "search": " ".join([theme_by_id[s["theme"]]["name_cn"], s["title"], s["id"], s["category"], s["floor"], s["desc"]]),
        })
    for e in all_endings:
        if not e["image_path"]:
            continue
        represented.add((e["theme"], "ending", str(e["id"])))
        represented_paths.add(e["image_path"])
        steps_html = "<br>".join(f"{i}. {html.escape(st)}" for i, st in enumerate(e["unlock_steps"], 1))
        cards.append({
            "type": "ending", "type_label": "Ending", "theme": e["theme"],
            "name": f"Ending {e['id']}: {e['name']}", "id": f"IS{e['theme'][2:]} · {e['function']}", "img": "../" + e["image_path"],
            "meta": f"{theme_by_id[e['theme']]['name_cn']} · {e['name_en'] or e['function']} · Boss: {e['boss']}",
            "body": e["condition"], "extra": steps_html, "note": e["terminal_text"],
            "search": " ".join([theme_by_id[e["theme"]]["name_cn"], str(e["name"]), e["name_en"], e["function"], e["boss"], e["condition"]]),
        })
    for m in all_images:
        if not m["path"] or not m["ok"]:
            continue
        if m["type"] in ("collectible", "stage", "ending"):
            if m["path"] in represented_paths or (m["theme"], m["type"], m["id"]) in represented:
                continue
        cards.append({
            "type": "other", "type_label": m["type"].replace("_", " ").title(), "theme": m["theme"],
            "name": m["name"] or m["id"], "id": f"IS{m['theme'][2:]} · {m['type']}", "img": "../" + m["path"],
            "meta": f"{theme_by_id[m['theme']]['name_cn']} · {m['type']}",
            "body": "", "extra": "", "note": "", "search": " ".join([theme_by_id[m["theme"]]["name_cn"], m["name"], m["type"], m["id"]]),
        })

    card_html = []
    for c in cards:
        card_html.append(
            f'''<article class="card" data-type="{c['type']}" data-theme="{c['theme']}" data-search="{html.escape(c['search'].lower())}">
  <a href="{c['img']}" target="_blank"><img loading="lazy" src="{c['img']}" alt="{html.escape(c['name'])}"></a>
  <div class="body">
    <div class="top"><span class="badge {c['type']}">{html.escape(c['type_label'])}</span><span class="id">{html.escape(str(c['id']))}</span></div>
    <h3>{html.escape(c['name'])}</h3>
    <div class="meta">{html.escape(c['meta'])}</div>
    <p class="effect">{html.escape(c['body'] or '')}</p>
    <p class="extra">{c['extra']}</p>
    <p class="note">{html.escape(c['note'] or '')}</p>
  </div>
</article>''')

    type_counts = Counter(c["type"] for c in cards)
    theme_counts = Counter(c["theme"] for c in cards)
    theme_buttons = "".join(
        f'<button data-t="{t}"{" class=\"active\"" if t == "all" else ""}>{label}</button>'
        for t, label in [("all", "All themes")] + [(tid, f"IS{tid[2:]}") for tid in THEME_IDS]
    )
    type_buttons = "".join(
        f'<button data-f="{t}"{" class=\"active\"" if t == "all" else ""}>{label}</button>'
        for t, label in [("all", "All types"), ("collectible", "Collectibles"), ("stage", "Stages"), ("ending", "Endings"), ("other", "Other images")]
    )
    gallery_html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Arknights Integrated Strategies Visual Gallery (IS2–IS7)</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin:0; background:#101412; color:#e7e6df; font-family:system-ui,-apple-system,"Segoe UI",sans-serif; }}
  header {{ position:sticky; top:0; z-index:5; background:#101412ee; backdrop-filter:blur(8px); border-bottom:1px solid #2a332e; padding:14px 18px; }}
  h1 {{ font-size:18px; margin:0 0 10px; letter-spacing:.02em; }}
  .bar {{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; }}
  #q {{ flex:1; min-width:200px; padding:9px 12px; border-radius:8px; border:1px solid #334139; background:#17201b; color:#eee; }}
  .filters button {{ margin-right:5px; padding:6px 10px; border-radius:999px; border:1px solid #334139; background:#17201b; color:#bcd0c2; cursor:pointer; font-size:12px; }}
  .filters button.active {{ background:#276749; border-color:#3f9b74; color:#fff; }}
  #count {{ color:#8ea394; font-size:13px; margin-left:auto; }}
  main {{ padding:18px; display:grid; grid-template-columns:repeat(auto-fill,minmax(270px,1fr)); gap:14px; }}
  .card {{ background:#161d19; border:1px solid #28352e; border-radius:12px; overflow:hidden; display:flex; flex-direction:column; }}
  .card > a {{ display:flex; justify-content:center; align-items:center; min-height:120px; background:#0c100e; padding:8px; }}
  .card img {{ max-width:100%; max-height:180px; object-fit:contain; }}
  .card[data-type="stage"] img {{ max-height:none; }}
  .card .body {{ padding:12px; display:flex; flex-direction:column; gap:6px; }}
  .top {{ display:flex; justify-content:space-between; gap:8px; align-items:center; }}
  .badge {{ font-size:11px; padding:2px 7px; border-radius:999px; background:#20352b; color:#8fd3b0; }}
  .badge.stage {{ background:#2a2438; color:#c4a7f5; }} .badge.ending {{ background:#3b2323; color:#f4a3a3; }} .badge.other {{ background:#33301f; color:#e5c07b; }}
  .id {{ font-size:11px; color:#7c8d81; }}
  h3 {{ font-size:15px; margin:0; line-height:1.35; }}
  .meta {{ font-size:12px; color:#9fb4a5; }}
  .effect {{ margin:2px 0 0; font-size:13px; white-space:pre-line; }}
  .extra {{ margin:0; font-size:12px; color:#a8b9ae; }}
  .note {{ margin:0; font-size:12px; color:#819389; font-style:italic; }}
  .hidden {{ display:none !important; }}
</style></head><body>
<header>
  <h1>Arknights Integrated Strategies — Visual Gallery (IS2–IS7)</h1>
  <div class="bar">
    <div class="filters">{theme_buttons}</div>
    <div class="filters">{type_buttons}</div>
    <input id="q" placeholder="Search name, theme, effect, description…">
    <span id="count"></span>
  </div>
</header>
<main id="grid">
''' + "\n".join(card_html) + '''
</main>
<script>
const cards = [...document.querySelectorAll('.card')];
const q = document.getElementById('q');
const count = document.getElementById('count');
let filter = 'all', theme = 'all';
function apply() {
  const term = q.value.trim().toLowerCase();
  let n = 0;
  for (const c of cards) {
    const ok = (filter === 'all' || c.dataset.type === filter) && (theme === 'all' || c.dataset.theme === theme) && (!term || c.dataset.search.includes(term));
    c.classList.toggle('hidden', !ok);
    if (ok) n++;
  }
  count.textContent = n + ' / ' + cards.length + ' items';
}
document.querySelectorAll('.filters button[data-f]').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('.filters button[data-f]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); filter = b.dataset.f; apply();
}));
document.querySelectorAll('.filters button[data-t]').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('.filters button[data-t]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); theme = b.dataset.t; apply();
}));
q.addEventListener('input', apply);
apply();
</script>
</body></html>'''
    (DOCS / "gallery.html").write_text(gallery_html, encoding="utf-8")

    # ------------------------------------------------------------------
    # Overview doc
    # ------------------------------------------------------------------
    lines = [
        "# Integrated Strategies Arknights DB — themes overview\n",
        "Fan-made offline reference for Arknights Integrated Strategies **IS2–IS7**. "
        "Arknights assets and text belong to Hypergryph / Yostar.\n",
        "| Theme | Name (CN / EN) | CN release (PRTS Wiki) | Events | Collectibles | Stages | Endings | Images |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for t in themes:
        c = t["counts"]
        lines.append(f"| {t['abbrev']} | {t['name_cn']} / {t['name_en']} | {t.get('cn_release','') or '—'} | {c['events']} | {c['collectibles']} | {c['stages']} | {c['endings']} | {c['images']} |")
    lines += [
        "",
        "Release dates: CN dates are from PRTS Wiki. IS7 global release is from Gamermir. "
        "Global dates for IS2–IS6 are not recorded in this snapshot.",
        "",
        "Notes:",
        "- IS2 collectibles include 238 numbered entries plus 7 PCS (`剧团之密`) entries.",
        "- IS4 also has 47 foldartal, 20 collapse paradigms and a deep-investigation ending (`短暂光芒`) in `themes/is4/data/json/endings_extra.json`.",
        "- IS5 has 78 stage entries = 77 valid + 1 invalid hidden-stage placeholder (`(ISW-DF_%3F%3F%3F)`); its 6 endings = 5 numbered endings + hidden death branch `无迹可寻`.",
        "- IS6 has 106 coins (`通宝`) and 12 presences (`岁时`) as extra datasets.",
        "- IS7 also includes 44 parts (`零件`: 16 加工品, 19 自然物, 9 概念体) in `themes/is7/data/json/parts.json`.",
        "- Event option totals include both initial options and options inside outcome scenes (the `scope` column distinguishes them).",
        "",
        "## Per-theme folders",
        "",
        "| Theme | Data | Docs | Images | Sources |",
        "|---|---|---|---|---|",
    ]
    for t in themes:
        tid = t["id"]
        lines.append(f"| {t['abbrev']} | `themes/{tid}/data/` | `themes/{tid}/docs/` | `themes/{tid}/assets/images/` | `themes/{tid}/raw/` |")
    lines += [
        "",
        "## Unified data (repo root)",
        "",
        "- `data/integrated_strategies.db` — SQLite database with `theme` column on every table",
        "- `data/json/*.json` — unified JSON exports",
        "- `data/csv/*.csv` — unified CSV exports",
        "- `docs/gallery.html` — searchable gallery for all themes and image types",
        "- `docs/themes_overview.md` — this file",
        "",
        "Rebuild: `python3 _tools/build_unified.py`",
        "",
    ]
    (DOCS / "themes_overview.md").write_text("\n".join(lines), encoding="utf-8")

    print("Built unified database:", db_path)
    for t in themes:
        print(f"  {t['abbrev']}: {t['counts']}")
    print("gallery cards:", len(cards), dict(type_counts), dict(theme_counts))


if __name__ == "__main__":
    main()
