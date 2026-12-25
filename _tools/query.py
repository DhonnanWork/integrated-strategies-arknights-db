#!/usr/bin/env python3
"""Query helper for the IS7 SQLite database.

Usage:
  python3 _tools/query.py search <keyword>
  python3 _tools/query.py event <keyword>
  python3 _tools/query.py collectible <keyword>
  python3 _tools/query.py part <keyword>
  python3 _tools/query.py stage <keyword>
  python3 _tools/query.py endings
  python3 _tools/query.py sql "<SELECT ...>"
"""
import json
import sqlite3
import sys
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "data" / "is7.db"


def conn():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def like(term):
    return f"%{term}%"


def cmd_search(term):
    con = conn()
    print(f"=== Events matching {term!r} ===")
    for r in con.execute("SELECT event_key,title,type,floors,description FROM events WHERE title LIKE ? OR description LIKE ? OR options_json LIKE ? LIMIT 20", (like(term),) * 3):
        print(f"\n[{r['title']}] {r['type']} floors={r['floors']} key={r['event_key']}\n{r['description'][:300]}")
        for o in json.loads(con.execute("SELECT options_json FROM events WHERE event_key=?", (r['event_key'],)).fetchone()[0]):
            print("  -", o["label"], "=>", o["result"], ("[" + o["extra"] + "]") if o["extra"] else "")
    print(f"\n=== Collectibles matching {term!r} ===")
    for r in con.execute("SELECT * FROM collectibles WHERE name LIKE ? OR effect LIKE ? OR description LIKE ? OR acquisition LIKE ? LIMIT 20", (like(term),) * 4):
        print(f"{r['id']} | {r['name']} | rarity={r['rarity']} | {r['effect']} | {r['acquisition']}")
    print(f"\n=== Parts matching {term!r} ===")
    for r in con.execute("SELECT * FROM parts WHERE name LIKE ? OR effect LIKE ? OR description LIKE ? LIMIT 20", (like(term),) * 3):
        print(f"{r['id']} | {r['name']} | {r['type']} | {r['effect']} | {r['description']}")
    print(f"\n=== Stages matching {term!r} ===")
    for r in con.execute("SELECT * FROM stages WHERE title LIKE ? OR desc LIKE ? LIMIT 20", (like(term),) * 2):
        print(f"{r['title']} | floor={r['floor']} | category={r['category']} | enemy_count={r['enemy_count']}")


def cmd_event(term):
    con = conn()
    rows = con.execute("SELECT * FROM events WHERE title LIKE ? OR event_key LIKE ?", (like(term), like(term))).fetchall()
    for r in rows:
        print(f"## {r['title']}  ({r['event_key']}, {r['type']}, floors {r['floors']})")
        print(r["description"])
        if r["notes"] and r["notes"] != "[]":
            print("Notes:", ", ".join(json.loads(r["notes"])))
        print("Options:")
        for o in json.loads(r["options_json"]):
            print(f"  - {o['label']} => {o['result']}" + (f" [{o['extra']}]" if o["extra"] else ""))
        print("Outcomes:")
        for sc in json.loads(r["outcomes_json"]):
            print(f"  * {sc['scene']}: {sc['text']}")
            for oo in sc.get("options", []):
                print(f"      - {oo['label'] or '·'}: {oo['result']}")
        print()


def cmd_simple(table, term, extra_cols):
    con = conn()
    cols = ", ".join(extra_cols)
    rows = con.execute(f"SELECT {cols} FROM {table} WHERE name LIKE ?", (like(term),)).fetchall()
    for r in rows:
        print(" | ".join(str(r[c]) for c in extra_cols))


def cmd_stage(term):
    con = conn()
    rows = con.execute("SELECT * FROM stages WHERE title LIKE ?", (like(term),)).fetchall()
    for r in rows:
        print(f"## {r['title']}  ({r['code']}, floor {r['floor']}, {r['category']}{', DLC I' if r['dlc'] else ''})")
        print(f"Image: {r['image_path']}")
        print(f"Deploy limit {r['deploy_limit']} | initial COST {r['initial_cost']} | life {r['life_points']} | enemy count {r['enemy_count']} | map {r['map_size']} | min time {r['min_time']}")
        print(r["desc"])
        for em in json.loads(r["emergency_json"] or "[]"):
            print(f"[{em.get('subtype') or em.get('template')}] {em.get('desc','')}\n  {em.get('intel','')}")
        for e in con.execute("SELECT enemy,count,min_count FROM stage_enemies WHERE stage=? ORDER BY id", (r["title"],)):
            print(f"  - {e['enemy']} x{e['count']}" + (f" (min {e['min_count']})" if e["min_count"] else ""))
        print()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    if cmd == "search":
        cmd_search(sys.argv[2])
    elif cmd == "event":
        cmd_event(sys.argv[2])
    elif cmd == "collectible":
        cmd_simple("collectibles", sys.argv[2], ["id", "name", "rarity", "effect", "description", "acquisition", "condition", "image_path"])
    elif cmd == "part":
        cmd_simple("parts", sys.argv[2], ["id", "name", "type", "rarity", "price", "effect", "description", "image_path"])
    elif cmd == "stage":
        cmd_stage(sys.argv[2])
    elif cmd == "endings":
        con = conn()
        for r in con.execute("SELECT * FROM endings ORDER BY id"):
            print(f"Ending {r['id']}: {r['name']} {r['function']}\n  Boss: {r['boss']}\n  Condition: {r['condition']}\n")
            for i, s in enumerate(json.loads(r["unlock_steps_json"]), 1):
                print(f"  {i}. {s}")
            print()
    elif cmd == "sql":
        con = conn()
        for r in con.execute(sys.argv[2]):
            print(dict(r))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
