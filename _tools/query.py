#!/usr/bin/env python3
"""Query helper for the unified Integrated Strategies SQLite database (IS2-IS7).

Usage:
  python3 _tools/query.py themes
  python3 _tools/query.py search <keyword> [--theme is2]
  python3 _tools/query.py event <keyword> [--theme is3]
  python3 _tools/query.py collectible <keyword> [--theme is4]
  python3 _tools/query.py stage <keyword> [--theme is5]
  python3 _tools/query.py endings [--theme is6]
  python3 _tools/query.py part <keyword>            (IS7 parts)
  python3 _tools/query.py sql "<SELECT ...>"

Theme ids: is2, is3, is4, is5, is6, is7 (omit for all themes).
"""
import json
import sqlite3
import sys
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "data" / "integrated_strategies.db"


def conn():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def like(term):
    return f"%{term}%"


def theme_clause(theme, col="theme"):
    if theme:
        return f" AND {col}=?", (theme,)
    return "", ()


def cmd_themes(theme=None):
    con = conn()
    for r in con.execute("SELECT * FROM themes ORDER BY id"):
        c = json.loads(r["counts_json"])
        print(f"[{r['abbrev']}] {r['name_cn']} / {r['name_en']}")
        print(f"  release: {r['cn_release']} (CN, {r['cn_release_source']})" + (f"; global {r['global_release']} ({r['global_release_source']})" if r["global_release"] else ""))
        print(f"  events {c.get('events')} (options {c.get('event_options')}) | collectibles {c.get('collectibles')} (EN {c.get('collectibles_en')}) | stages {c.get('stages')} (EN {c.get('stages_en')}) | endings {c.get('endings')} (EN {c.get('endings_en')}) | images {c.get('images')}")
        print(f"  EN event scenes/choices: {c.get('event_scenes_en')}/{c.get('event_choices_en')}")
        print(f"  data: {r['data_dir']} | docs: {r['docs_dir']} | EN doc: docs/en/{r['id']}.md")
        if r["prts_url"]:
            print(f"  PRTS: {r['prts_url']}")
        print()


def cmd_search(term, theme=None):
    con = conn()
    cond, extra_args = theme_clause(theme)
    print(f"=== Events matching {term!r}" + (f" in {theme}" if theme else "") + " ===")
    for r in con.execute(f"SELECT * FROM events WHERE (title LIKE ? OR description LIKE ? OR options_json LIKE ? OR outcomes_json LIKE ?){cond} LIMIT 20", (like(term),) * 4 + extra_args):
        print(f"\n[{r['theme']}][{r['title']}] {r['type']} floors={r['floors']} key={r['event_key']}\n{r['description'][:300]}")
        for o in json.loads(r["options_json"]):
            print("  -", o["label"], "=>", o["result"], ("[" + o["extra"] + "]") if o.get("extra") else "")
    print(f"\n=== Collectibles matching {term!r} ===")
    for r in con.execute(f"SELECT * FROM collectibles WHERE (name LIKE ? OR name_en LIKE ? OR effect LIKE ? OR effect_en LIKE ? OR description LIKE ? OR description_en LIKE ? OR acquisition LIKE ? OR acquisition_en LIKE ?){cond} LIMIT 30", (like(term),) * 8 + extra_args):
        en_name = f" / {r['name_en']}" if r["name_en"] else f" (zh-only)"
        print(f"[{r['theme']}] {r['collectible_id']} | {r['name']}{en_name} | rarity={r['rarity']} | {r['effect_en'] or r['effect'] or r['description_en'] or r['description']} | {r['acquisition_en'] or r['acquisition']}")
    print(f"\n=== Stages matching {term!r} ===")
    for r in con.execute(f"SELECT * FROM stages WHERE (title LIKE ? OR name LIKE ? OR name_en LIKE ? OR desc LIKE ? OR desc_en LIKE ? OR stage_id LIKE ?){cond} LIMIT 20", (like(term),) * 6 + extra_args):
        print(f"[{r['theme']}] {r['title']}" + (f" / {r['name_en']}" if r["name_en"] else "") + f" | floor={r['floor']} | {r['category']} | enemies={r['enemy_count']}")
    print(f"\n=== English event scenes matching {term!r} ===")
    cond2, extra_args2 = theme_clause(theme)
    for r in con.execute(f"SELECT * FROM event_scenes_en WHERE (scene_id LIKE ? OR title LIKE ? OR description LIKE ?){cond2} LIMIT 20", (like(term),) * 3 + extra_args2):
        print(f"[{r['theme']}] {r['scene_id']} | {r['title']}\n  {r['description'][:300]}")
    print(f"\n=== English event choices matching {term!r} ===")
    for r in con.execute(f"SELECT * FROM event_choices_en WHERE (choice_id LIKE ? OR title LIKE ? OR description LIKE ?){cond2} LIMIT 20", (like(term),) * 3 + extra_args2):
        print(f"[{r['theme']}] {r['choice_id']} | {r['title']} | {r['description']}")
    print(f"\n=== Theme datasets matching {term!r} ===")
    cond2, extra_args2 = theme_clause(theme)
    for r in con.execute(f"SELECT theme,kind,data_json FROM theme_data WHERE data_json LIKE ?{cond2} LIMIT 20", (like(term),) + extra_args2):
        print(f"[{r['theme']}] {r['kind']}")


def cmd_event(term, theme=None):
    con = conn()
    cond, extra_args = theme_clause(theme)
    rows = con.execute(f"SELECT * FROM events WHERE (title LIKE ? OR event_key LIKE ? OR description LIKE ?){cond}", (like(term), like(term), like(term)) + extra_args).fetchall()
    for r in rows:
        print(f"## [{r['theme']}] {r['title']}  ({r['event_key']}, {r['type']}, floors {r['floors']})")
        print(r["description"])
        notes = json.loads(r["notes_json"] or "[]")
        if notes:
            print("Notes:", ", ".join(map(str, notes)))
        print("Options:")
        for o in json.loads(r["options_json"]):
            print(f"  - {o['label']} => {o['result']}" + (f" [{o['extra']}]" if o.get("extra") else ""))
        outs = json.loads(r["outcomes_json"] or "[]")
        if outs:
            print("Outcomes:")
            for sc in outs:
                label = sc.get("scene") or sc.get("scene_type") or sc.get("label") or sc.get("id") or "result"
                text = sc.get("text") or sc.get("description") or ""
                print(f"  * {label}: {text}")
                for oo in sc.get("options", []) or []:
                    print(f"      - {oo.get('label') or '·'}: {oo.get('result') or oo.get('desc') or ''}")
        print()
    # Official English event scenes/choices from the EN game client
    cond2, extra_args2 = theme_clause(theme)
    sc_rows = con.execute(f"SELECT * FROM event_scenes_en WHERE (title LIKE ? OR description LIKE ? OR scene_id LIKE ?){cond2} LIMIT 20", (like(term),) * 3 + extra_args2).fetchall()
    ch_rows = con.execute(f"SELECT * FROM event_choices_en WHERE (title LIKE ? OR description LIKE ? OR choice_id LIKE ?){cond2} LIMIT 30", (like(term),) * 3 + extra_args2).fetchall()
    for r in sc_rows:
        print(f"## [EN {r['theme']}] {r['title']} (scene `{r['scene_id']}`)")
        print(r["description"])
        print()
    for r in ch_rows:
        print(f"  - [EN {r['theme']}] `{r['choice_id']}` {r['title']} => {r['description']}" + (f" -> {r['next_scene_id']}" if r["next_scene_id"] else ""))
    if ch_rows:
        print()


def cmd_simple(theme, table, term, extra_cols):
    con = conn()
    cond, extra_args = theme_clause(theme)
    cols = ", ".join(extra_cols)
    idcol = "collectible_id AS id" if table == "collectibles" else "stage_id AS id"
    if table == "collectibles":
        where = "(name LIKE ? OR name_en LIKE ? OR effect LIKE ? OR effect_en LIKE ? OR description LIKE ? OR description_en LIKE ?)"
        params = (like(term),) * 6 + extra_args
    else:
        where = "(name LIKE ? OR name_en LIKE ?)"
        params = (like(term),) * 2 + extra_args
    rows = con.execute(f"SELECT theme, {idcol}, {cols} FROM {table} WHERE {where}{cond}", params).fetchall()
    for r in rows:
        print(" | ".join(str(r[c]) for c in r.keys()))


def cmd_stage(term, theme=None):
    con = conn()
    cond, extra_args = theme_clause(theme)
    rows = con.execute(f"SELECT * FROM stages WHERE (title LIKE ? OR name_en LIKE ? OR desc_en LIKE ? OR stage_id LIKE ? OR name LIKE ?){cond}", (like(term),) * 5 + extra_args).fetchall()
    for r in rows:
        print(f"## [{r['theme']}] {r['title']}" + (f" / {r['code']} {r['name_en']}" if r["name_en"] else " (zh-only)") + f"  (floor {r['floor']}, {r['category']}{', DLC ' + r['dlc'] if r['dlc'] else ''})")
        print(f"Stage id: {r['stage_id']} | Image: {r['image_path']} | EN: {r['en_status']}")
        print(f"Deploy limit {r['deploy_limit']} | initial COST {r['initial_cost']} | life {r['life_points']} | enemy count {r['enemy_count']} | map {r['map_size']} | min time {r['min_time']}")
        if r["desc_en"]:
            print(r["desc_en"])
        if r["desc"]:
            print(r["desc"])
        if r["intel"]:
            print("Intel:", r["intel"])
        for em in json.loads(r["emergency_json"] or "[]"):
            if isinstance(em, dict):
                print(f"[{em.get('subtype') or em.get('template') or 'emergency'}] {em.get('desc','')}")
                if em.get("intel"):
                    print(f"  {em['intel']}")
        for e in con.execute("SELECT enemy,count,min_count FROM stage_enemies WHERE theme=? AND stage=? ORDER BY id", (r["theme"], r["title"])):
            print(f"  - {e['enemy']} x{e['count']}" + (f" (min {e['min_count']})" if e["min_count"] else ""))
        print()


def cmd_endings(theme=None):
    con = conn()
    cond, extra_args = theme_clause(theme)
    for r in con.execute(f"SELECT * FROM endings WHERE 1=1{cond} ORDER BY theme, CAST(ending_id AS INTEGER), ending_id", extra_args):
        print(f"[{r['theme']}] Ending {r['ending_id']}: {r['name']} / {r['name_en'] or '—'} ({r['function']}) [{r['en_status']}]")
        if r["description_en"]:
            print(f"  EN description: {r['description_en']}")
        print(f"  Boss: {r['boss']}")
        print(f"  Condition: {r['condition']}")
        for i, s in enumerate(json.loads(r["unlock_steps_json"]), 1):
            print(f"  {i}. {s}")
        print()


def cmd_part(term):
    con = conn()
    rows = con.execute("SELECT data_json FROM theme_data WHERE theme='is7' AND kind='parts'").fetchall()
    for row in rows:
        for p in json.loads(row[0]):
            if term.lower() in json.dumps(p, ensure_ascii=False).lower():
                img = p.get("image_path", "")
                if img and not img.startswith("themes/"):
                    img = "themes/is7/" + img
                print(f"{p.get('id')} | {p.get('name')} | {p.get('type')} | {p.get('effect')} | {p.get('description')} | {img}")


def main():
    args = sys.argv[1:]
    theme = None
    if "--theme" in args:
        i = args.index("--theme")
        if i + 1 >= len(args):
            print("--theme needs a value (is2..is7)")
            return
        theme = args[i + 1].lower()
        args = args[:i] + args[i + 2:]
    if not args:
        print(__doc__)
        return
    cmd = args[0]
    if cmd == "themes":
        cmd_themes(theme)
    elif cmd == "search":
        cmd_search(args[1], theme)
    elif cmd == "event":
        cmd_event(args[1], theme)
    elif cmd == "collectible":
        cmd_simple(theme, "collectibles", args[1], ["name", "name_en", "rarity", "category", "effect", "effect_en", "description", "description_en", "acquisition", "acquisition_en", "condition", "en_status", "image_path"])
    elif cmd == "part":
        cmd_part(args[1])
    elif cmd == "stage":
        cmd_stage(args[1], theme)
    elif cmd == "endings":
        cmd_endings(theme)
    elif cmd == "sql":
        con = conn()
        for r in con.execute(args[1]):
            print(dict(r))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
