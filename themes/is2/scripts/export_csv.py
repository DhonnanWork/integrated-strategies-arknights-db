#!/usr/bin/env python3
"""Export IS2 JSON data to CSV files."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
J = ROOT / "data" / "json"
C = ROOT / "data" / "csv"
C.mkdir(parents=True, exist_ok=True)


def load(name):
    return json.loads((J / name).read_text(encoding="utf-8"))


def write_csv(name, rows, fieldnames=None):
    p = C / name
    if not rows:
        p.write_text("", encoding="utf-8")
        return
    if fieldnames is None:
        fieldnames = []
        for r in rows:
            for k in r:
                if k not in fieldnames:
                    fieldnames.append(k)
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in r.items()})
    print("wrote", p.name, len(rows))


def main():
    cols = load("collectibles.json")
    events = load("events.json")
    stages = load("stages.json")
    endings = load("endings.json")
    squads = load("squads.json")
    plays = load("plays.json")
    tactical = load("tactical_items.json")
    hall = load("hallucinations.json")
    deep = load("deep_investigation.json")
    monthly = load("monthly_squads.json")
    castle = load("castle_notes.json")
    backstage = load("backstage.json")
    illus = load("illustrations.json")
    diff = load("difficulties.json")

    write_csv("collectibles.csv", cols, ["id", "name", "iconId", "rarity", "rarity_label", "price", "price_num", "badge", "purchasable", "non_sequential", "series_cn", "series_en", "section", "effect", "description", "condition", "acquisition", "source_url"])

    # events summary
    ev_rows = []
    for e in events:
        ev_rows.append({
            "id": e["id"], "key": e["key"], "title": e["title"], "type": e["type"], "floors": e["floors"],
            "description": e["description"], "notes": " | ".join(e["notes"]), "options": " | ".join(o["label"] or o["result"] for o in e["options"]),
            "option_count": len(e["options"]), "outcome_count": len(e["outcomes"]), "image": e["image"], "source_url": e["source_url"],
        })
    write_csv("events.csv", ev_rows)

    # event options flattened
    opt_rows = []
    for e in events:
        for i, o in enumerate(e["options"], 1):
            opt_rows.append({
                "event_id": e["id"], "event_title": e["title"], "event_type": e["type"], "floors": e["floors"], "scope": "initial",
                "scene": e["outcomes"][0]["scene"] if e["outcomes"] else "开始", "option_index": i, "mode": o["mode"], "label": o["label"],
                "icon": o["icon"], "result": o["result"], "extra": o["extra"], "dest": o["dest"],
            })
        for oi, oc in enumerate(e["outcomes"], 1):
            for i, o in enumerate(oc["options"], 1):
                opt_rows.append({
                    "event_id": e["id"], "event_title": e["title"], "event_type": e["type"], "floors": e["floors"], "scope": f"outcome:{oi}",
                    "scene": oc["scene"], "option_index": i, "mode": o["mode"], "label": o["label"],
                    "icon": o["icon"], "result": o["result"], "extra": o["extra"], "dest": o["dest"],
                })
    write_csv("event_options.csv", opt_rows)

    out_rows = []
    for e in events:
        for i, oc in enumerate(e["outcomes"], 1):
            out_rows.append({
                "event_id": e["id"], "event_title": e["title"], "outcome_index": i, "scene": oc["scene"], "title": oc["title"],
                "text": oc["text"], "options": " | ".join((o["label"] + ":" if o["label"] else "") + o["result"] for o in oc["options"]),
            })
    write_csv("event_outcomes.csv", out_rows)

    # stages summary
    st_rows = []
    for s in stages:
        st_rows.append({
            "title": s["title"], "code": s["code"], "name": s["name"], "id": s["id"], "category": s["category"], "floor": s["floor"], "dlc": s["dlc"],
            "difficulty": s["difficulty"], "deploy_limit": s["deploy_limit"], "initial_cost": s["initial_cost"], "cost_limit": s["cost_limit"],
            "life_points": s["life_points"], "enemy_count": s["enemy_count"], "quick_enemy_count": s["quick_enemy_count"], "map_size": s["map_size"],
            "min_time": s["min_time"], "desc": s["desc"], "intel": s["intel"], "special_terrain": s["special_terrain"],
            "emergency_count": len(s["emergency"]), "emergency_desc": " | ".join(x.get("desc", "") for x in s["emergency"]),
            "emergency_intel": " | ".join(x.get("intel", "") for x in s["emergency"] if x.get("intel")),
            "enemy_types": len(s["enemies"]), "device_count": len(s["devices"]),
            "devices": " | ".join(d["name"] for d in s["devices"]),
            "battle_event": s.get("battle_event", ""), "battle_event_floors": s.get("battle_event_floors", ""), "source_url": s["source_url"],
        })
    write_csv("stages.csv", st_rows)

    en_rows = []
    for s in stages:
        for i, en in enumerate(s["enemies"], 1):
            en_rows.append({
                "stage_id": s["id"], "stage_title": s["title"], "stage_code": s["code"], "category": s["category"], "floor": s["floor"],
                "enemy_index": i, "enemy_name": en["name"], "count": en["count"], "min_count": en["min_count"], "level": en["level"], "stats": en["stats"],
            })
    write_csv("stage_enemies.csv", en_rows)

    em_rows = []
    for s in stages:
        for em in s["emergency"]:
            em_rows.append({
                "stage_id": s["id"], "stage_title": s["title"], "template": em["template"], "subtype": em["subtype"], "name": em["name"],
                "difficulty": em["difficulty"], "desc": em["desc"], "intel": em["intel"], "deploy_limit": em.get("deploy_limit", ""),
                "initial_cost": em.get("initial_cost", ""), "life_points": em.get("life_points", ""), "enemy_count": em.get("enemy_count", ""),
            })
    write_csv("stage_emergency.csv", em_rows)

    dv_rows = []
    for s in stages:
        for d in s["devices"]:
            dv_rows.append({"stage_id": s["id"], "stage_title": s["title"], "device_name": d["name"], "level": d["level"], "deploy_count": d["deploy_count"], "skill": d["skill"], "fields": d["fields"]})
    write_csv("stage_devices.csv", dv_rows)

    # endings
    e_rows = []
    for e in endings:
        e_rows.append({
            "id": e["id"], "key": e["key"], "function": e["function"], "name_cn": e["name_cn"], "name_en": e["name_en"], "boss": e["boss"],
            "stage": e["stage"], "condition": e["condition"], "tagline": e["tagline"], "terminal_text": e["terminal_text"],
            "unlock_steps": " | ".join(f"{i+1}. {x}" for i, x in enumerate(e["unlock_steps"])), "key_collectibles": e["key_collectibles"],
            "key_collectible_ids": e["key_collectible_ids"], "image_file": e["image_file"], "prts_url": e["prts_url"],
        })
    write_csv("endings.csv", e_rows)

    write_csv("squads.csv", squads)
    write_csv("plays.csv", plays, ["index", "kind", "name_cn", "name_en", "effect", "description", "notes", "icon_file", "source_url"])
    write_csv("tactical_items.csv", tactical, ["id", "name", "device", "effect", "icon_file", "device_icon_file", "source_url"])
    write_csv("hallucinations_basic.csv", hall["basic"])
    write_csv("hallucinations_fusions.csv", [{"components": " + ".join(f["components"]), "name": f["name"], "effect": f["effect"], "description": f["description"], "notes": f["notes"], "text": f["text"]} for f in hall["fusions"]])
    write_csv("deep_investigation.csv", [{
        "id": d["id"], "title": d["title"], "description": d["description"],
        "life_points": d["initial"].get("life_points", ""), "hope": d["initial"].get("hope", ""), "originium_ingots": d["initial"].get("originium_ingots", ""), "squad_size": d["initial"].get("squad_size", ""),
        "goal": d["goal"], "operators": d["operators"], "no_initial_recruit": d["no_initial_recruit"], "initial_recruitment": d["initial_recruitment"],
        "initial_collectibles": d["initial_collectibles"], "allowed_squads": d["allowed_squads"], "special_environment": d["special_environment"],
        "rewards": d["rewards"], "source_url": d["source_url"],
    } for d in deep])
    write_csv("monthly_squads.csv", [{
        "id": m["id"], "title": m["title"], "month": m["month"], "description": m["description"], "members": m["members"],
        "initial_collectibles": [c["name"] + f" ({c['id']})" for c in m["initial_collectibles"]], "squad_restrictions": m["squad_restrictions"],
        "mission": m["mission"], "rewards": [f"{r['name']}x{r['count']}" for r in m["rewards"]], "source_url": m["source_url"],
    } for m in monthly])
    write_csv("castle_notes.csv", castle["levels"])
    write_csv("backstage.csv", backstage["nodes"])
    write_csv("illustrations.csv", illus, ["id", "title", "description", "image_file", "is_main_illustration", "source_url"])
    write_csv("difficulties.csv", diff)


if __name__ == "__main__":
    main()
