#!/usr/bin/env python3
"""Validate IS2 outputs against raw PRTS wikitext and write a validation report."""
import csv, glob, json, os, re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
J = ROOT / "data" / "json"
C = ROOT / "data" / "csv"
RAW = ROOT / "raw"
IMG = ROOT / "assets" / "images"
out = []
ok_all = True


def check(name, cond, detail=""):
    global ok_all
    out.append(("PASS" if cond else "FAIL") + f" | {name}" + (f" | {detail}" if detail else ""))
    if not cond:
        ok_all = False


def load(name):
    return json.loads((J / name).read_text(encoding="utf-8"))


# JSON parse
json_files = sorted(J.glob("*.json"))
for f in json_files:
    try:
        json.loads(f.read_text(encoding="utf-8"))
        check(f"JSON parse {f.name}", True)
    except Exception as e:
        check(f"JSON parse {f.name}", False, str(e))

cols = load("collectibles.json")
events = load("events.json")
stages = load("stages.json")
endings = load("endings.json")
meta = load("meta.json")

# collectibles vs raw
raw_col = (RAW / "傀影与猩红孤钻_长生者宝盒.wiki").read_text(encoding="utf-8")
raw_col_n = len(re.findall(r"\{\{收藏品\s*\n", raw_col))
check("collectibles count == raw templates", len(cols) == raw_col_n == 245, f"json={len(cols)} raw={raw_col_n}")
seq = [c["id"] for c in cols if c["id"].isdigit()]
check("collectible IDs 001..238 complete/no gaps", seq == [f"{i:03d}" for i in range(1, 239)], f"n={len(seq)}")
check("PCS collectibles 7", [c["id"] for c in cols if c["id"].startswith("PCS")] == [f"PCS{i:02d}" for i in range(1, 8)])
check("collectibles all have name/iconId/effect", all(c["name"] and c["iconId"] and c["effect"] for c in cols))
check("collectible series counts", dict(Counter(c["series_cn"] for c in cols)) == {"生存助力": 44, "斗争之物": 48, "专业工具": 47, "巧用收藏": 37, "荣耀之证": 16, "叙事珍奇": 21, "剧团之密": 7, "尘封遗物": 25})

# events vs raw
raw_ev = (RAW / "傀影与猩红孤钻_事件一览.wiki").read_text(encoding="utf-8")
raw_ev_keys = re.findall(r"^\|(事件\d+)=", raw_ev, re.M)
raw_choices = raw_ev.count("{{ISEvent/choose")
raw_scenes = raw_ev.count("{{ISEvent/scene")
opt_flat = sum(len(e["options"]) for e in events) + sum(len(o["options"]) for e in events for o in e["outcomes"])
outcome_n = sum(len(e["outcomes"]) for e in events)
check("events count == raw event keys", len(events) == len(raw_ev_keys) == 45, f"json={len(events)} raw={len(raw_ev_keys)}")
check("events keys 1..45 ordered", [e["key"] for e in events] == [f"事件{i}" for i in range(1, 46)])
check("event options == raw ISEvent/choose templates", opt_flat == raw_choices == 201, f"json={opt_flat} raw={raw_choices}")
check("event scenes == raw ISEvent/scene templates", len(events) + outcome_n == raw_scenes == 167, f"json={len(events)+outcome_n} raw={raw_scenes}")
check("all events have description/options", all(e["description"] and e["options"] for e in events))
check("event types distribution", dict(Counter(e["type"] for e in events)) == {"不期而遇": 42, "安全的角落": 1, "幕间余兴": 1, "古堡馈赠": 1}, str(dict(Counter(e["type"] for e in events))))

# stages vs raw
stage_titles = json.loads((RAW / "_stage_titles.json").read_text(encoding="utf-8"))
raw_stage_files = sorted(glob.glob(str(RAW / "ISW-*.wiki")))
raw_em = 0
raw_enemy_tpl = 0
for f in raw_stage_files:
    t = Path(f).read_text(encoding="utf-8")
    raw_em += t.count("{{突袭关卡信息")
    raw_enemy_tpl += t.count("{{敌方情报")
check("stages count == raw stage pages == list", len(stages) == len(raw_stage_files) == len(stage_titles) == 54, f"json={len(stages)} files={len(raw_stage_files)}")
check("stage titles match raw page list order", [s["title"] for s in stages] == stage_titles)
check("stage ids unique", len(set(s["id"] for s in stages)) == 54)
check("stage codes counts", dict(Counter(s["code"] for s in stages)) == {"ISW-NO": 36, "ISW-DF": 9, "ISW-DU": 4, "ISW-SP": 5})
check("emergency variants == raw 突袭关卡信息", sum(len(s["emergency"]) for s in stages) == raw_em == 36, f"json={sum(len(s['emergency']) for s in stages)} raw={raw_em}")
check("all stages have enemies/desc/id", all(s["enemies"] and s["desc"] and s["id"] for s in stages))
check("enemy rows total 398", sum(len(s["enemies"]) for s in stages) == 398)
check("all ISW-NO have quick count", all(s["quick_enemy_count"] for s in stages if s["code"] == "ISW-NO"))
check("all stages have floor", all(s["floor"] for s in stages), str([s["title"] for s in stages if not s["floor"]]))
check("38 stages with expansion II marker? (8)", sum(1 for s in stages if s["dlc"]) == 8, f"n={sum(1 for s in stages if s['dlc'])}")

# endings
check("endings count 4", len(endings) == 4)
check("endings all have boss/stage/condition", all(e["boss"] and e["stage"] and e["condition"] for e in endings))
check("ending key collectible IDs resolve", all(set(e["key_collectible_ids"]) <= set(c["id"] for c in cols) for e in endings))

# meta counts align
mc = meta["counts"]
check("meta counts align", mc["events"] == len(events) and mc["collectibles"] == len(cols) and mc["stages"] == len(stages) and mc["endings"] == len(endings))

# raw archive
raw_pages = len(list(RAW.glob("*.wiki")))
check("raw wiki pages archived", raw_pages >= 64, f"n={raw_pages}")
idx = json.loads((RAW / "_index.json").read_text(encoding="utf-8"))
check("raw index entries", len(idx) >= 64, f"n={len(idx)}")
for t in stage_titles:
    if not (RAW / (re.sub(r'[\\/:*?"<>|\s]+', "_", t) + ".wiki")).exists():
        check(f"raw stage exists {t}", False)
check("all 54 raw stage files exist", all((RAW / (re.sub(r'[\\/:*?"<>|\s]+', "_", t) + ".wiki")).exists() for t in stage_titles))

# images
man = json.loads((IMG / "manifest.json").read_text(encoding="utf-8"))
tc = Counter((m["type"], m["ok"]) for m in man)
check("image manifest count 392", len(man) == 392, str(len(man)))
check("all images ok & files exist", all(m["ok"] and (ROOT / m["path"]).exists() and (ROOT / m["path"]).stat().st_size > 100 for m in man))
check("collectible images 245", sum(1 for m in man if m["type"] == "collectible") == 245)
check("stage maps 54", sum(1 for m in man if m["type"] == "stage") == 54)
check("all collectibles have icon file", all((IMG / "collectibles" / f"{c['id']}.png").exists() for c in cols))
check("all stages have map file", all((IMG / "stages" / f"{s['id']}.jpg").exists() for s in stages))

# CSV
csv_expect = {
    "collectibles.csv": 245, "events.csv": 45, "event_options.csv": 201, "event_outcomes.csv": 122,
    "stages.csv": 54, "stage_enemies.csv": 398, "stage_emergency.csv": 36, "stage_devices.csv": 10,
    "endings.csv": 4, "squads.csv": 10, "plays.csv": 26, "tactical_items.csv": 6,
    "hallucinations_basic.csv": 13, "hallucinations_fusions.csv": 7, "deep_investigation.csv": 12,
    "monthly_squads.csv": 8, "castle_notes.csv": 155, "backstage.csv": 45, "illustrations.csv": 41, "difficulties.csv": 20,
}
for fn, n in csv_expect.items():
    p = C / fn
    if not p.exists():
        check(f"CSV exists {fn}", False)
        continue
    with p.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    check(f"CSV rows {fn} == {n}", len(rows) == n, f"got {len(rows)}")

# docs
for fn in ["01_overview_mechanics.md", "02_endings.md", "03_events.md", "04_collectibles.md", "05_stages.md", "06_theme_systems.md", "07_quick_reference.md"]:
    check(f"doc exists {fn}", (ROOT / "docs" / fn).exists() and (ROOT / "docs" / fn).stat().st_size > 1000)

summary = ["VALIDATION REPORT — IS2 scrape", f"overall: {'ALL PASS' if ok_all else 'HAS FAILURES'}", f"checks: {len(out)}", ""] + out
(ROOT / "raw" / "_validation.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
print("\n".join(summary[:4]))
fails = [l for l in out if l.startswith("FAIL")]
print("FAILS:", len(fails))
for l in fails:
    print(l)
