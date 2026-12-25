#!/usr/bin/env python3
"""Build the Arknights IS7 database from archived PRTS pages.

Outputs:
- data/json/*.json
- data/csv/*.csv
- data/is7.db (SQLite)
- docs/*.md generated reference documents
"""
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "_tools"))
import parse_all as P  # noqa: E402

SRC = ROOT / "sources" / "prts_wikitext"
TXT = ROOT / "sources" / "prts_rendered_text"
DATA = ROOT / "data"
JSOND = DATA / "json"
CSVD = DATA / "csv"
DOCS = ROOT / "docs"
for d in (JSOND, CSVD, DOCS):
    d.mkdir(parents=True, exist_ok=True)


def write_json(name, obj):
    (JSOND / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def write_csv(name, rows, fieldnames=None):
    rows = list(rows)
    if not rows:
        return
    if fieldnames is None:
        fieldnames = list(rows[0].keys())
    with (CSVD / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------------------
# Parse structured data
# ---------------------------------------------------------------------------
collectibles = P.parse_collectibles((SRC / "collectibles.wiki").read_text(encoding="utf-8"))
parts = P.parse_parts((SRC / "parts.wiki").read_text(encoding="utf-8"))
events = P.parse_events((SRC / "events.wiki").read_text(encoding="utf-8"))

stage_meta = P.stage_meta_from_list((SRC / "stage_list_all.wiki").read_text(encoding="utf-8"))
stages = []
for fn in sorted((SRC / "stages").glob("*.wiki")):
    st = P.parse_stage(fn.read_text(encoding="utf-8"))
    title = fn.stem.replace("_", " ")
    # stage title is "ISW-NO 猎犬病原" etc; restore from filename mapping using code/name if missing
    if st.get("code") and st.get("name"):
        title = f"{st['code']} {st['name']}"
    meta = stage_meta.get(title, {})
    st["title"] = title
    st["category"] = meta.get("category", "")
    st["floor"] = meta.get("floor", "")
    st["dlc"] = meta.get("dlc", "")
    st["prts_url"] = "https://prts.wiki/w/" + title.replace(" ", "_")
    stages.append(st)

# Preserve table order for stages
order = []
sec = (SRC / "stage_list_all.wiki").read_text(encoding="utf-8").split("==沉沦者的黑流树海==")[1].split("\n==", 1)[0]
for m in re.finditer(r"\[\[(ISW-[^|\]]+)\|", sec):
    if m.group(1) not in order:
        order.append(m.group(1))
stages.sort(key=lambda s: (order.index(s["title"]) if s["title"] in order else 999, s["title"]))
stage_by_title = {s["title"]: s for s in stages}

# enemies summary
enemy_map = {}
for st in stages:
    for e in st["enemies"]:
        name = e["name"]
        info = enemy_map.setdefault(name, {"name": name, "stages": [], "max_count": None, "min_occurs": []})
        info["stages"].append(st["title"])
        try:
            c = int(float(e["count"])) if e["count"] not in ("", None) else None
            if c is not None:
                info["max_count"] = c if info["max_count"] is None else max(info["max_count"], c)
        except Exception:
            pass
        if e.get("min_count"):
            info["min_occurs"].append({"stage": st["title"], "min": e["min_count"]})
enemies = sorted(enemy_map.values(), key=lambda x: x["name"])

# Endings (curated from PRTS main page region/endings and database sections)
endings = [
    {
        "id": 1,
        "name": "强制重启",
        "function": "reboot()",
        "boss": "ISW-DF 永无安宁 / ISW-DF 痛苦将息",
        "condition": "任意难度，未持有【怦然信标】及【祭日之契】时，完成 ISW-DF 永无安宁（或追猎版本 ISW-DF 痛苦将息），通过第 V 层。",
        "unlock_steps": [
            "无需前置结局。",
            "在第 V 层击败【卡德霍，黑流之源】对应的最终关卡 ISW-DF 永无安宁；若行动力耗尽触发追猎，则面对 ISW-DF 痛苦将息。",
            "战斗时不持有【怦然信标】与【祭日之契】，任意难度通过第 V 层即可完成结局。",
        ],
        "terminal_text": "“你”还会继续尝试的，对吗？错误原因：子线程因栈空间不足发生致命错误，进程终止。",
        "key_collectibles": [],
        "prts_url": "https://prts.wiki/w/沉沦者的黑流树海/黑流数据库",
    },
    {
        "id": 2,
        "name": "维度重构",
        "function": "reshape()",
        "boss": "ISW-DF 混沌源阶理论（可选更艰难战斗 ISW-DF 失恒常量）",
        "condition": "完成结局【强制重启】解锁后，在第 V 层找到正确的【命运所指】并击败 ISW-DF 混沌源阶理论；通关时不持有【怦然信标】及【祭日之契】。",
        "unlock_steps": [
            "先完成一次结局 1【强制重启】，解锁本结局的相关选项与收藏品。",
            "获取【沙盘α】：第 II–IV 层带「线人与线索」标记的不期而遇【线人】中选择「我受雇于梅兰德」；效果：我方部署费用 +2。",
            "获取【沙盘β】：第 I–III 层诡意行商大概率以 1 源石锭出售；效果：我方部署费用 +3。",
            "抵达第 V 层时地图刷新 3 个【命运所指】：2 个为「好奇心与死」，1 个为「窥视箱中」。同时持有沙盘α与沙盘β时，正确的「窥视箱中」会被标记为「谜题与谜底」。",
            "若进入「好奇心与死」：本次寻找失败，可选择获得 1 个收藏品；未标记时可消耗 50 源石锭立即标记。",
            "进入正确的「窥视箱中」，选择「保护证据，查缴那些机器！」后节点变为险路恶敌【混沌源阶理论】；击败后且不持有怦然信标/祭日之契，完成结局 2。",
            "（可选）持有【祭日之契】时可在窥视箱中选择「等等，这东西不太对劲」开启更艰难战斗【失恒常量】。",
        ],
        "terminal_text": "她始终会在这里等“你”。错误原因：调试器已附加到目标进程，会话即将终止。",
        "key_collectibles": ["沙盘α", "沙盘β"],
        "prts_url": "https://prts.wiki/w/沉沦者的黑流树海/黑流数据库#Ending_02：维度重构",
    },
    {
        "id": 3,
        "name": "纠缠，调和",
        "function": "reconcile()",
        "boss": "ISW-DF 畸症（玻利瓦尔，症结之核）",
        "condition": "完成结局【强制重启】解锁后，在第 II–IV 层【先行一步】选择「尝试探索树的源头」获得【怦然信标】，再以持有怦然信标的状态通过第 V 层战斗进入第 VI 层并通关。",
        "unlock_steps": [
            "先完成一次结局 1【强制重启】，解锁本结局的相关选项与收藏品。",
            "第 II–IV 层进入【先行一步】（事件「未涉足之树」等），选择「尝试探索树的源头」，派出一名干员。",
            "下一层开始时该干员回归（不会进阶），带来 2 希望与收藏品【怦然信标】：我方单位生命 -40%，敌方单位生命 +20%。",
            "（可选削弱）携带对应标记时获取三件克制收藏品：①「神明之殇」在【泪之聚落】选「倾囊资助」消耗全部源石锭获得【击坠“神明”】；②「文明之烬」在【失与得】选「复原“文明”」消耗随机 2 件自然物获得【焚毁“文明”】；③「光明之末」在普通作战【无效验尸】完成后选择获得【湮没“光明”】。",
            "持有【怦然信标】并通过第 V 层战斗后，进入第 VI 层【盲目者所见】。",
            "第 VI 层起点右侧【命运所指】可进行【调谐仪式】，提交三件削弱收藏品降低最终 Boss 能力；【源私钥】可作弊替代任一需求。",
            "通过第 VI 层 / 击败 ISW-DF 畸症，完成结局 3。",
        ],
        "terminal_text": "它们发现“你”了。错误原因：在尝试写入时发生冲突；请求因无法解析中枢地址而终止。",
        "key_collectibles": ["怦然信标", "击坠“神明”", "焚毁“文明”", "湮没“光明”", "源私钥"],
        "prts_url": "https://prts.wiki/w/沉沦者的黑流树海/黑流数据库#Ending_03：纠缠，调和",
    },
    {
        "id": 4,
        "name": "旧日重燃",
        "function": "replicate()",
        "boss": "ISW-DF 熄日",
        "condition": "内容拓展·一后，完成一次游戏结局解锁；在第 I/II 层险路尽头选「帮助倒下的探险家同伴」获得【谒日之祈】，在第 III 层起进入【熄日余径】取得【祭日之契】，通过第 V 层后进入第 VI 层并通关。",
        "unlock_steps": [
            "【内容拓展·一】更新后，完成一次游戏结局，解锁本结局相关收藏品。",
            "在第 I 或第 II 层【险路尽头】选择「帮助倒下的探险家同伴」，消耗 10 源石锭获得收藏品【谒日之祈】。",
            "持有【谒日之祈】后：第 III 层险路恶敌更艰难；从第 III 层起地图右侧出现独立子区域【熄日余径】（至少 6 个节点，最短距离 2 节点，不与主区域连通，必须使用加工品抵达）。",
            "【熄日余径】中的作战属于下一层关卡且有所变化；探险者会在战斗中提供部署费用，在完成后续目标前需保证其存活；完成其中的普通作战后，探险者在结算时加入 1 个带「出土文物？」标记的随机收藏品。",
            "【大红按钮】：在熄日余径的【命运所指】遭遇；探险者存活时选择「这个按钮是做什么用的？」进入特殊战斗【灰坑】。战斗中探险者变成「沉沦的探险者」，不再提供部署费用并挖掘遗迹；保护数分钟后可启动技能强制结束关卡，获得【祭日之契】（所有干员再部署时间 +50%；使用加工品移动后立即损毁；后续区域的熄日余径消失）。",
            "（可选）【制图桌】不期而遇选择「端详那册精致的图纸」获得【生命蓝图】：敌方攻击/移速 +30%、最大生命 +50%，精英和领袖登场 30 秒内受到物法伤害 -50%，本结局最终 Boss 出现额外敌人。",
            "若探险者在熄日余径战斗中首次倒下：会提示探险家负伤走散；进入任意无节点标记的不期而遇遭遇【手术祭坛】，选「小心地移除电极」失去一半目标生命上限，获得【破碎噩兆】（探险者重新出现在熄日余径，且部分关卡出现位置更安全）。",
            "持有【祭日之契】并通过第 V 层战斗后进入第 VI 层，拯救【熄日】者沉沦之人；通过第 VI 层 / 击败 ISW-DF 熄日，完成结局 4。",
        ],
        "terminal_text": "“你”好像就是不肯放弃。这里没有新的错误原因，我们或许很快会见面。",
        "key_collectibles": ["谒日之祈", "祭日之契", "生命蓝图", "破碎噩兆"],
        "prts_url": "https://prts.wiki/w/沉沦者的黑流树海/黑流数据库#Ending_04：旧日重燃",
    },
]

# Attach local image paths / source URLs (downloaded by _tools/fetch_images.py)
manifest_path = ROOT / "assets" / "images" / "manifest.json"
image_manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
man_index = {(m["type"], str(m["id"])): m for m in image_manifest}
for c in collectibles:
    c["image_path"] = f"assets/images/collectibles/{c['id']}.png"
    c["image_url"] = man_index.get(("collectible", str(c["id"])), {}).get("source_url", "")
for p in parts:
    p["image_path"] = f"assets/images/parts/{p['id']}.png"
    p["image_url"] = man_index.get(("part", str(p["id"])), {}).get("source_url", "")
for s in stages:
    s["image_path"] = f"assets/images/stages/{s['id']}.jpg" if s.get("id") else ""
    s["image_url"] = man_index.get(("stage", s["title"]), {}).get("source_url", "")
for e in endings:
    e["image_path"] = f"assets/images/endings/ending_{e['id']}.jpg"
    e["image_url"] = man_index.get(("ending", str(e["id"])), {}).get("source_url", "")

# Meta
meta = {
    "theme_cn": "沉沦者的黑流树海",
    "theme_en": "The Black Flow of the Drowning Seekers",
    "abbrev": "IS7 / IS#7",
    "cn_release": "2026-07-17",
    "global_release": "2026-12-23 (Gamermir)",
    "cn_end": "2027-03-10 16:00:00",
    "unlock": "通关主题曲 3-8",
    "developer_sources": ["PRTS Wiki (中文, primary)", "Arknights Terra Wiki", "Bilibili Wiki 调查记录", "moegirl", "yituliu endings guide"],
    "counts": {
        "events": len(events),
        "collectibles": len(collectibles),
        "parts": len(parts),
        "stages": len(stages),
        "unique_enemies": len(enemies),
        "endings": len(endings),
        "images": len(image_manifest),
    },
    "gallery": "docs/gallery.html",
    "image_manifest": "assets/images/manifest.json",
    "prts_url": "https://prts.wiki/w/沉沦者的黑流树海",
    "notes": "事件文本/数值以 PRTS 2026-12 抓取版本为准；DLC 内容可能继续更新。",
}

write_json("collectibles.json", collectibles)
write_json("parts.json", parts)
write_json("events.json", events)
write_json("stages.json", stages)
write_json("enemies.json", enemies)
write_json("endings.json", endings)
write_json("meta.json", meta)

# CSV outputs
write_csv("collectibles.csv", collectibles, ["id", "name", "rarity", "price", "effect", "description", "condition", "acquisition", "badge", "image_path", "image_url"])
write_csv("parts.csv", parts, ["id", "name", "type", "rarity", "price", "sell_price", "effect", "description", "condition", "acquisition", "image_path", "image_url"])
write_csv("events.csv", [{**{k: e[k] for k in ("key", "title", "type", "floors", "description")},
                          "options": len(e["options"])} for e in events])
write_csv("event_options.csv", [
    {"event_key": e["key"], "event_title": e["title"], "option_index": i + 1, "label": o["label"],
     "result": o["result"], "extra": o["extra"], "dest": o["dest"], "mode": o["mode"]}
    for e in events for i, o in enumerate(e["options"])
])
write_csv("stages.csv", [
    {"title": s["title"], "name": s["name"], "code": s["code"], "category": s["category"], "floor": s["floor"],
     "dlc": s["dlc"], "difficulty": s["normal"].get("difficulty", ""), "deploy_limit": s["normal"].get("deploy_limit", ""),
     "initial_cost": s["normal"].get("initial_cost", ""), "life_points": s["normal"].get("life_points", ""),
     "enemy_count": s["normal"].get("enemy_count", ""), "map_size": s["normal"].get("map_size", ""),
     "min_time": s["normal"].get("min_time", ""), "desc": s["normal"].get("desc", ""),
     "image_path": s["image_path"], "image_url": s["image_url"]}
    for s in stages
])
write_csv("stage_enemies.csv", [
    {"stage": s["title"], "enemy": e["name"], "display_name": e["display_name"],
     "count": e["count"], "min_count": e["min_count"], "level": e["level"]}
    for s in stages for e in s["enemies"]
])
write_csv("endings.csv", [{k: v for k, v in e.items() if k not in ("unlock_steps", "key_collectibles")} for e in endings])

# ---------------------------------------------------------------------------
# SQLite database
# ---------------------------------------------------------------------------
db_path = DATA / "is7.db"
if db_path.exists():
    db_path.unlink()
con = sqlite3.connect(db_path)
cur = con.cursor()
cur.executescript("""
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, event_key TEXT, title TEXT, type TEXT, floors TEXT,
  description TEXT, notes TEXT, options_json TEXT, outcomes_json TEXT
);
CREATE TABLE event_options (
  id INTEGER PRIMARY KEY AUTOINCREMENT, event_key TEXT, event_title TEXT, idx INTEGER,
  label TEXT, result TEXT, extra TEXT, dest TEXT, mode TEXT, icon TEXT
);
CREATE TABLE collectibles (
  id TEXT PRIMARY KEY, name TEXT, rarity INTEGER, price TEXT, effect TEXT, description TEXT,
  condition TEXT, acquisition TEXT, badge TEXT, image_path TEXT, image_url TEXT
);
CREATE TABLE parts (
  id TEXT PRIMARY KEY, name TEXT, type TEXT, rarity TEXT, price TEXT, sell_price TEXT,
  effect TEXT, description TEXT, condition TEXT, acquisition TEXT, image_path TEXT, image_url TEXT
);
CREATE TABLE stages (
  title TEXT PRIMARY KEY, name TEXT, code TEXT, category TEXT, floor TEXT, dlc TEXT,
  difficulty TEXT, deploy_limit TEXT, initial_cost TEXT, cost_limit TEXT, life_points TEXT,
  enemy_count TEXT, map_size TEXT, min_time TEXT, desc TEXT, devices_json TEXT, emergency_json TEXT,
  image_path TEXT, image_url TEXT
);
CREATE TABLE stage_enemies (
  id INTEGER PRIMARY KEY AUTOINCREMENT, stage TEXT, enemy TEXT, display_name TEXT,
  count TEXT, min_count TEXT, level TEXT
);
CREATE TABLE endings (
  id INTEGER PRIMARY KEY, name TEXT, function TEXT, boss TEXT, condition TEXT,
  unlock_steps_json TEXT, terminal_text TEXT, key_collectibles_json TEXT, prts_url TEXT,
  image_path TEXT, image_url TEXT
);
CREATE TABLE images (
  id INTEGER PRIMARY KEY AUTOINCREMENT, entity_type TEXT, entity_id TEXT, name TEXT,
  path TEXT, source_url TEXT, ok INTEGER
);
""")
cur.execute("INSERT INTO meta VALUES (?,?)", ("meta", json.dumps(meta, ensure_ascii=False)))
for e in events:
    cur.execute("INSERT INTO events (event_key,title,type,floors,description,notes,options_json,outcomes_json) VALUES (?,?,?,?,?,?,?,?)",
                (e["key"], e["title"], e["type"], e["floors"], e["description"], json.dumps(e["notes"], ensure_ascii=False),
                 json.dumps(e["options"], ensure_ascii=False), json.dumps(e["outcomes"], ensure_ascii=False)))
    for i, o in enumerate(e["options"]):
        cur.execute("INSERT INTO event_options (event_key,event_title,idx,label,result,extra,dest,mode,icon) VALUES (?,?,?,?,?,?,?,?,?)",
                    (e["key"], e["title"], i + 1, o["label"], o["result"], o["extra"], o["dest"], o["mode"], o["icon"]))
for c in collectibles:
    try:
        rar = int(c["rarity"]) if c["rarity"] != "" else None
    except Exception:
        rar = None
    cur.execute("INSERT OR REPLACE INTO collectibles VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (c["id"], c["name"], rar, c["price"], c["effect"], c["description"], c["condition"], c["acquisition"], c["badge"], c["image_path"], c["image_url"]))
for p in parts:
    cur.execute("INSERT OR REPLACE INTO parts VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (p["id"], p["name"], p["type"], p["rarity"], p["price"], p["sell_price"], p["effect"], p["description"], p["condition"], p["acquisition"], p["image_path"], p["image_url"]))
for s in stages:
    n = s["normal"]
    cur.execute("INSERT OR REPLACE INTO stages VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (s["title"], s["name"], s["code"], s["category"], s["floor"], s["dlc"],
                 n.get("difficulty", ""), n.get("deploy_limit", ""), n.get("initial_cost", ""), n.get("cost_limit", ""),
                 n.get("life_points", ""), n.get("enemy_count", ""), n.get("map_size", ""), n.get("min_time", ""),
                 n.get("desc", ""), json.dumps(s["devices"], ensure_ascii=False), json.dumps(s["emergency"], ensure_ascii=False),
                 s["image_path"], s["image_url"]))
    for e in s["enemies"]:
        cur.execute("INSERT INTO stage_enemies (stage,enemy,display_name,count,min_count,level) VALUES (?,?,?,?,?,?)",
                    (s["title"], e["name"], e["display_name"], e["count"], e["min_count"], e["level"]))
for e in endings:
    cur.execute("INSERT INTO endings VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (e["id"], e["name"], e["function"], e["boss"], e["condition"],
                 json.dumps(e["unlock_steps"], ensure_ascii=False), e["terminal_text"],
                 json.dumps(e["key_collectibles"], ensure_ascii=False), e["prts_url"], e["image_path"], e["image_url"]))
for m in image_manifest:
    cur.execute("INSERT INTO images (entity_type,entity_id,name,path,source_url,ok) VALUES (?,?,?,?,?,?)",
                (m["type"], str(m["id"]), m["name"], m["path"], m["source_url"], 1 if m.get("ok") else 0))
con.commit()
con.close()

# ---------------------------------------------------------------------------
# Markdown docs
# ---------------------------------------------------------------------------
main_txt = (TXT / "沉沦者的黑流树海.txt").read_text(encoding="utf-8")


def slice_between(text, start, end=None):
    lines = text.splitlines()
    i = next((idx for idx, l in enumerate(lines) if l.strip() == start), None)
    if i is None:
        return ""
    if end:
        j = next((idx for idx in range(i + 1, len(lines)) if lines[idx].strip() == end), len(lines))
    else:
        j = len(lines)
    return "\n".join(lines[i:j]).strip()


def md_escape(s):
    return str(s or "").replace("|", "\\|").replace("\n", "<br>")


# 01_overview
overview = f"""# Arknights IS7 — 沉沦者的黑流树海 / The Black Flow of the Drowning Seekers

This folder is a local database and reference for Arknights Integrated Strategies #7 (IS7).

## Quick facts

| Field | Value |
|---|---|
| Chinese title | 沉沦者的黑流树海 |
| English title | The Black Flow of the Drowning Seekers |
| CN release | 2026-07-17 (PRTS Wiki) |
| Global release | 2026-12-23 (Gamermir) |
| CN end date | 2027-03-10 16:00 |
| Unlock | Clear Main Story 3-8 |
| Endings | 4 (Ending 4 added in Content Expansion I) |
| Events | {len(events)} (PRTS event page, including variants/special nodes) |
| Collectibles | {len(collectibles)} |
| Parts / 零件 | {len(parts)} (16 加工品, 19 自然物, 9 概念体) |
| Stages | {len(stages)} |
| Unique enemies listed in stages | {len(enemies)} |
| Local images | {len(image_manifest)} icons/maps/CGs in `assets/images/` |
| Visual gallery | `docs/gallery.html` |

## What is unique about IS7

- **Non-linear floor map**: instead of a straight node chain, each floor is a grid-like map with paths; movement costs **Action Points (行动力 / AP)**. You reveal nodes as you approach.
- **Three-part economy**: Originium Ingots (源石锭), Hope (希望), Life Points/Shields, and the new **Parts (零件)** system:
  - **加工品 (Processed parts)**: movement tools (teleports, extra range, special node access).
  - **自然物 (Natural objects)**: investments that increase in value over time; can be sold or used in events.
  - **概念体 (Conceptual entities)**: passive/conditional buffs that activate on certain node types.
- **Exits / 险路尽头 vs 险路小径**: 险路尽头 converts leftover AP into Hope and allows stored recruitment vouchers; 险路小径 carries leftover AP forward and gives a precious processed part.
- **New nodes**: 应急助力 (emergency hire), 秘境行商 (Mechanist shop + seed cultivation), 曲折密道 (paired teleport), 羽瞰点 (reveal vision), 居民据点/流窜居民 (mobile enemy markers), 误入奇境 (hidden tree-hole floor), 先行一步 (send an operator ahead), 实托邦/理想源 (utopia area effects), 追猎 (hunt if AP runs out).
- **4 endings** with route-defining collectibles and conditions. See `docs/03_regions_and_endings.md`.

## Folder map

| Path | What it contains |
|---|---|
| `data/is7.db` | SQLite database (all tables) |
| `data/json/` | Structured JSON: events, collectibles, parts, stages, enemies, endings, meta |
| `data/csv/` | CSV exports for spreadsheets |
| `assets/images/` | Local item icons (collectibles/parts), stage maps, ending CGs + `manifest.json` |
| `docs/gallery.html` | **Searchable visual gallery** with all item icons, stage maps and ending CGs |
| `docs/01_overview.md` | This overview |
| `docs/02_mechanics.md` | Core mechanics + start/difficulty text from PRTS |
| `docs/03_regions_and_endings.md` | Areas/floors, ending conditions and steps |
| `docs/04_node_types.md` | All map node types |
| `docs/05_events.md` | All events with options/outcomes |
| `docs/06_collectibles.md` | All 251 collectibles |
| `docs/07_parts.md` | All 44 parts |
| `docs/08_stages.md` | All 77 stages, enemy lists, emergency intel |
| `docs/09_operators_merchants.md` | Special operators, emergency hire, shops |
| `docs/10_meta_progression.md` | Monthly commissions, source stack, Life Game tech tree |
| `docs/11_lore_database.md` | Lore database index (utopias, endings transcripts, tags) |
| `docs/13_quick_answers.md` | Quick answers: Uncharted Tree, Informant, Originium Formula Transformer, endings |
| `sources/prts_wikitext/` | Archived source wikitext |
| `sources/prts_rendered_text/` | Full rendered text dumps from PRTS |
| `_tools/query.py` | Quick CLI query helper for `data/is7.db` |

## Search examples

```bash
python3 _tools/query.py search 沙盘
python3 _tools/query.py event 线人
python3 _tools/query.py collectible 怦然信标
python3 _tools/query.py part 小八界
python3 _tools/query.py stage 猎犬病原
```

Image fields are included in the SQLite tables (`image_path`, `image_url`), `data/json/`, and `data/csv/`. The `images` table lists every downloaded file with its entity type/id and original source URL.
"""
(DOCS / "01_overview.md").write_text(overview, encoding="utf-8")

# 02_mechanics
mech = ["# IS7 Mechanics (PRTS rendered reference)\n",
        "Core rules, difficulty, start conditions, and theme-specific systems.\n"]
mech.append("## 本主题下的独特机制与机制调整\n")
mech.append(slice_between(main_txt, "本主题下的独特机制与机制调整", "开始探索"))
mech.append("\n## 开始探索（常规行动、难度、分队、加成）\n")
mech.append(slice_between(main_txt, "开始探索", "区域"))
(DOCS / "02_mechanics.md").write_text("\n\n".join(mech), encoding="utf-8")

# 03 regions + endings
reg = ["# IS7 Regions (区域) & Endings (结局)\n", "## 区域 / Floors\n", slice_between(main_txt, "区域", "事件节点"),
       "\n## 结局 / Endings\n", slice_between(main_txt, "结局", "本月委托栏"), "\n## Ending route details (structured)\n"]
for e in endings:
    reg.append(f"### Ending {e['id']}: {e['name']} `{e['function']}`\n")
    reg.append(f"- **Boss:** {e['boss']}")
    reg.append(f"- **Condition:** {e['condition']}")
    reg.append(f"- **Key collectibles:** {', '.join(e['key_collectibles']) or '—'}")
    reg.append(f"\n<img src=\"../{e['image_path']}\" alt=\"{e['name']}\" width=\"480\">\n")
    reg.append("- **Steps:**")
    for i, step in enumerate(e["unlock_steps"], 1):
        reg.append(f"  {i}. {step}")
    reg.append("")
(DOCS / "03_regions_and_endings.md").write_text("\n".join(reg), encoding="utf-8")

# 04 node types
nodes = "# IS7 Node Types (事件节点)\n\n" + slice_between(main_txt, "事件节点", "结局")
(DOCS / "04_node_types.md").write_text(nodes, encoding="utf-8")

# 05 events
ev_md = ["# IS7 Events (不期而遇 / special nodes)\n",
         f"Total parsed from PRTS: {len(events)} entries. Floors use Roman numerals I–VI; 0/i = special layers; blank = special node not tied to normal floor.\n"]
for i, e in enumerate(events, 1):
    ev_md.append(f"## {i}. {e['title']}\n")
    ev_md.append(f"- **Key:** `{e['key']}` | **Type:** {e['type'] or '—'} | **Floors:** {e['floors'] or 'special / any'}")
    if e["notes"]:
        ev_md.append(f"- **Notes:** {' / '.join(e['notes'])}")
    ev_md.append(f"\n{e['description']}\n")
    ev_md.append("| Option | Result / Requirement | Extra |")
    ev_md.append("|---|---|---|")
    for o in e["options"]:
        ev_md.append(f"| {md_escape(o['label'])} | {md_escape(o['result'])} | {md_escape(o['extra'])} |")
    if e["outcomes"]:
        ev_md.append("\n**Outcome scenes / branches:**\n")
        for sc in e["outcomes"]:
            text = sc["text"].strip()
            line = f"- **{sc['scene'] or '结果'}**: {text}"
            if sc["options"]:
                opts = "; ".join(f"{x['label'] or '·'} → {x['result']}" for x in sc["options"])
                line += f" *(options: {opts})*"
            ev_md.append(line)
    ev_md.append("")
(DOCS / "05_events.md").write_text("\n".join(ev_md), encoding="utf-8")

# 06 collectibles
col_md = ["# IS7 Collectibles — 拟造物质编目 (No.001–251)\n",
          "Tip: open [`docs/gallery.html`](gallery.html) for a searchable visual gallery.\n"]
col_md.append("| Image | ID | Name | Rarity | Effect | Acquisition / Condition | Description |")
col_md.append("|---|---|---|---|---|---|---|")
for c in collectibles:
    acq = c["acquisition"]
    if c["condition"]:
        acq = (acq + " / " if acq else "") + "条件: " + c["condition"]
    if c["badge"]:
        acq = (acq + " " if acq else "") + f"[{c['badge']}]"
    img = f"<img src=\"../{c['image_path']}\" width=\"56\" alt=\"{md_escape(c['name'])}\">"
    col_md.append(f"| {img} | {c['id']} | {md_escape(c['name'])} | {c['rarity']} | {md_escape(c['effect'])} | {md_escape(acq)} | {md_escape(c['description'])} |")
(DOCS / "06_collectibles.md").write_text("\n".join(col_md), encoding="utf-8")

# 07 parts
part_md = ["# IS7 Parts — 引擎配件目录 (44 total)\n",
           "Tip: open [`docs/gallery.html`](gallery.html) for a searchable visual gallery.\n"]
for typ in ("加工品", "自然物", "概念体"):
    part_md.append(f"\n## {typ}\n")
    part_md.append("| Image | ID | Name | Rarity | Price | Effect | Description / Note |")
    part_md.append("|---|---|---|---|---|---|---|")
    for p in [x for x in parts if x["type"] == typ]:
        extra = p["description"]
        if p["condition"]:
            extra += " / 条件: " + p["condition"]
        if p["acquisition"]:
            extra += " / 获取: " + p["acquisition"]
        img = f"<img src=\"../{p['image_path']}\" width=\"56\" alt=\"{md_escape(p['name'])}\">"
        part_md.append(f"| {img} | {p['id']} | {md_escape(p['name'])} | {p['rarity']} | {md_escape(p['price'])} | {md_escape(p['effect'])} | {md_escape(extra)} |")
(DOCS / "07_parts.md").write_text("\n".join(part_md), encoding="utf-8")

# 08 stages
st_md = ["# IS7 Stages (77 total)\n",
         "Stages include base release and `[I]` Content Expansion I stages. Hazard/emergency columns show the emergency intel when available.\n"]
last_group = None
for s in stages:
    group = (s["category"], s["floor"])
    if group != last_group:
        st_md.append(f"\n## {s['category'] or 'Other'} — Floor {s['floor'] or 'special/any'}\n")
        last_group = group
    n = s["normal"]
    st_md.append(f"### {s['title']}{' [I]' if s['dlc'] else ''}\n")
    if s.get("image_path"):
        st_md.append(f"<img src=\"../{s['image_path']}\" alt=\"{md_escape(s['title'])} map\" width=\"480\">\n")
    base = f"- **ID:** `{s['id']}` | **Difficulty:** {n.get('difficulty','')} | **Deploy limit:** {n.get('deploy_limit','')} | **Initial COST:** {n.get('initial_cost','')} | **Life points:** {n.get('life_points','')} | **Enemy count:** {n.get('enemy_count','')} | **Map:** {n.get('map_size','')} | **Min time:** {n.get('min_time','')}"
    st_md.append(base)
    if n.get("desc"):
        st_md.append(f"- **Description:** {n['desc']}")
    if s["emergency"]:
        for em in s["emergency"]:
            st_md.append(f"- **{em.get('subtype') or em.get('template')}:** {em.get('desc','')}")
            if em.get("intel"):
                st_md.append(f"  - Intel: {em['intel']}")
    if s["enemies"]:
        en = "; ".join(f"{e['display_name'] or e['name']} ×{e['count'] or '?'}" + (f" (min {e['min_count']})" if e.get("min_count") else "") for e in s["enemies"])
        st_md.append(f"- **Enemies:** {en}")
    if s["devices"]:
        dv = "; ".join(f"{d['name']} ({d['skill']})" for d in s["devices"])
        st_md.append(f"- **Devices:** {dv}")
    st_md.append(f"- **PRTS:** {s['prts_url']}")
    st_md.append("")
# fix possibly bad dedicated line not needed
(DOCS / "08_stages.md").write_text("\n".join(st_md), encoding="utf-8")

# 09 operators/merchants
ops_md = """# IS7 Special Operators, Emergency Hire & Shops

## Mechanist (机械师)

- IS7's exclusive 6★ Defender, progression tied to the Life Game tech tree, similar to IS6's Radian.
- Full profile, voice lines and progression: `sources/prts_rendered_text/沉沦者的黑流树海__实践者列表.txt` (includes monthly 理想践行者 / practice operators) and PRTS `沉沦者的黑流树海/实践者列表`.
- Mechanist also runs the **秘境行商** shop.

## 应急助力 (Emergency Hire)

- Node type: hire operators with Originium Ingots; each visit refreshes 8 operators.
- 5–6 regular operators cost 4 Originium Ingots each; 2–3 IS-exclusive operators are free (Rhodes Island special 5★ first, then reserve 3★).
- Entering the node allows hiring up to 3 operators; all hired operators join already promoted (已进阶).
- Can pay Originium Ingots to refresh: 4, then +4 each time, up to 4 refreshes per node.
- Does not appear on Floor I or VI.
- Full dialogue/reference: `sources/prts_rendered_text/沉沦者的黑流树海__应急助力.txt`.

## 诡意行商 (Canny Merchant / 坎诺特)

- Can buy vouchers, tactical items, collectibles and parts; floor-1 shop now offers more than Vanguard/Caster/Medic vouchers.
- Investment system is shared only within this theme; rewards unlock at cumulative 15 / 50 / 125 / 250 / 500 ingots.
- With Life Game "脊髓": refresh shop stock; costs 4, +4 each refresh, max 4 per node.
- With Life Game "额叶": can sell unwanted parts.
- At cumulative 50, special provocation interaction with Canot: choose to listen or demand a discount -> special shop battle (死箱 before Floor 4, 活木 from Floor 4 onward); clearing lets you loot the shop but closes all future 诡意行商 nodes for the run.
- Shop battle features Canot safes: deploy operators to open safes and buy for 0; Canot reclaims safes and gains damage reduction; killing him steals some safes; letting him escape takes your ingots and unopened safes.
- Full reference/dialogue: `sources/prts_rendered_text/沉沦者的黑流树海__诡意行商.txt`.

## 秘境行商 (Mechanist's Secret Shop)

- Buy/sell parts; cultivate seeds with Originium Ingots for in-run parts or account-wide bonuses.
- Seed cultivation can yield run parts or cross-run buffs.
- Full reference/dialogue: `sources/prts_rendered_text/沉沦者的黑流树海__秘境行商.txt`.
"""
(DOCS / "09_operators_merchants.md").write_text(ops_md, encoding="utf-8")

# 10 meta
meta_md = "# IS7 Monthly Commissions, Source Stack & Life Game\n\n" + \
          slice_between(main_txt, "本月委托栏", "黑流数据库")
(DOCS / "10_meta_progression.md").write_text(meta_md, encoding="utf-8")

# 11 lore/database
lore_md = """# IS7 Lore & Database (黑流数据库)

The full rendered PRTS database is archived at:
`sources/prts_rendered_text/沉沦者的黑流树海__黑流数据库.txt`

It contains:

- 拓扑展览 — exploration record / topology entries
- 乌托邦幸福论 — utopia & 实托邦 effects, ideals and policies
- 谐波序列 — harmonic sequence / tags
- 分形索引 — Ending 01–04 detailed transcripts and requirements (强制重启 / 维度重构 / 纠缠，调和 / 旧日重燃)
- 襁褓培育室 — cradle creatures
- 标记绘图集录 — map node marker iconography
- 探索情报板 — theme tips, quotes, anonymous messages

For structured ending conditions see `docs/03_regions_and_endings.md` and `data/json/endings.json`.
"""
(DOCS / "11_lore_database.md").write_text(lore_md, encoding="utf-8")

# 12 sources
src_md = """# Sources & Methodology

Primary source: **PRTS Wiki** (Chinese, ARK: Endfield? no — Arknights CN wiki at https://prts.wiki).

Fetched pages (raw wikitext archived in `sources/prts_wikitext/`):

- 沉沦者的黑流树海 (main page: mechanics, difficulties, regions, nodes, endings, rewards, Life Game)
- 沉沦者的黑流树海/事件一览 (41 entries)
- 沉沦者的黑流树海/拟造物质编目 (251 collectibles)
- 沉沦者的黑流树海/引擎配件目录 (44 parts)
- 沉沦者的黑流树海/黑流数据库 (lore, utopias, ending transcripts)
- 沉沦者的黑流树海/实践者列表 (monthly operators)
- 沉沦者的黑流树海/应急助力, 诡意行商, 秘境行商 (node details)
- 关卡一览/活动关卡 + 77 individual ISW stage pages
- 沉沦者的黑流树海/关卡敌人数量速查

Supplementary English/Chinese references used for spot checks:

- Arknights Terra Wiki: https://arknights.wiki.gg/wiki/The_Black_Flow_of_the_Drowning_Seekers
- Gamermir (global release date): https://www.gamermir.com/arknights/articles/arknights-black-flow-drowning-seekers-leaks
- Bilibili Wiki 调查记录 (event narratives)
- moegirl 沉沦者的黑流树海
- yituliu endings guide

Rebuild command:

```bash
python3 _tools/build_database.py
```

Corrections or newer data: please open an issue or submit a pull request.
"""
(DOCS / "12_sources.md").write_text(src_md, encoding="utf-8")

import html as _html

cards = []
for c in collectibles:
    cards.append({
        "type": "collectible", "type_label": "Collectible", "name": c["name"], "id": c["id"],
        "img": "../" + c["image_path"],
        "meta": f"Rarity {c['rarity']} · No.{c['id']}",
        "body": c["effect"], "extra": " / ".join(x for x in [c["acquisition"], ("条件: " + c["condition"]) if c["condition"] else ""] if x),
        "note": c["description"], "search": " ".join([c["name"], c["effect"], c["description"], c["acquisition"], c["id"]]),
    })
for p in parts:
    cards.append({
        "type": "part", "type_label": "Part · " + p["type"], "name": p["name"], "id": p["id"],
        "img": "../" + p["image_path"],
        "meta": f"{p['type']} · Rarity {p['rarity']} · Price {p['price'] or '—'}",
        "body": p["effect"], "extra": p["description"], "note": "",
        "search": " ".join([p["name"], p["type"], p["effect"], p["description"], p["id"]]),
    })
for s in stages:
    n = s["normal"]
    cards.append({
        "type": "stage", "type_label": "Stage", "name": s["title"], "id": s["id"],
        "img": "../" + s["image_path"],
        "meta": f"Floor {s['floor'] or '—'} · {s['category']} · enemies {n.get('enemy_count','')} · deploy {n.get('deploy_limit','')}",
        "body": n.get("desc", ""), "extra": f"{n.get('map_size','')} · min time {n.get('min_time','')} · PRTS: {s['prts_url']}",
        "note": "", "search": " ".join([s["title"], s["id"], s["category"], s["floor"], n.get("desc", "")]),
    })
for e in endings:
    cards.append({
        "type": "ending", "type_label": "Ending", "name": f"Ending {e['id']}: {e['name']}", "id": e["function"],
        "img": "../" + e["image_path"],
        "meta": f"{e['function']} · Boss: {e['boss']}",
        "body": e["condition"], "extra": "<br>".join(f"{i}. {_html.escape(st)}" for i, st in enumerate(e["unlock_steps"], 1)),
        "note": e["terminal_text"], "search": " ".join([e["name"], e["function"], e["boss"], e["condition"]]),
    })

card_html = []
for c in cards:
    card_html.append(f'''<article class="card" data-type="{c['type']}" data-search="{_html.escape(c['search'].lower())}">
  <a href="{c['img']}" target="_blank"><img loading="lazy" src="{c['img']}" alt="{_html.escape(c['name'])}"></a>
  <div class="body">
    <div class="top"><span class="badge {c['type']}">{_html.escape(c['type_label'])}</span><span class="id">{_html.escape(str(c['id']))}</span></div>
    <h3>{_html.escape(c['name'])}</h3>
    <div class="meta">{_html.escape(c['meta'])}</div>
    <p class="effect">{_html.escape(c['body'] or '')}</p>
    <p class="extra">{c['extra']}</p>
    <p class="note">{_html.escape(c['note'] or '')}</p>
  </div>
</article>''')

gallery_html = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Arknights IS7 Visual Gallery</title>
<style>
  :root { color-scheme: dark; }
  body { margin:0; background:#101412; color:#e7e6df; font-family:system-ui,-apple-system,"Segoe UI",sans-serif; }
  header { position:sticky; top:0; z-index:5; background:#101412ee; backdrop-filter:blur(8px); border-bottom:1px solid #2a332e; padding:14px 18px; }
  h1 { font-size:18px; margin:0 0 10px; letter-spacing:.02em; }
  .bar { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
  #q { flex:1; min-width:220px; padding:9px 12px; border-radius:8px; border:1px solid #334139; background:#17201b; color:#eee; }
  .filters button { margin-right:6px; padding:7px 11px; border-radius:999px; border:1px solid #334139; background:#17201b; color:#bcd0c2; cursor:pointer; }
  .filters button.active { background:#276749; border-color:#3f9b74; color:#fff; }
  #count { color:#8ea394; font-size:13px; margin-left:auto; }
  main { padding:18px; display:grid; grid-template-columns:repeat(auto-fill,minmax(270px,1fr)); gap:14px; }
  .card { background:#161d19; border:1px solid #28352e; border-radius:12px; overflow:hidden; display:flex; flex-direction:column; }
  .card > a { display:flex; justify-content:center; align-items:center; min-height:120px; background:#0c100e; padding:8px; }
  .card img { max-width:100%; max-height:180px; object-fit:contain; }
  .card[data-type="stage"] img { max-height:none; }
  .card .body { padding:12px; display:flex; flex-direction:column; gap:6px; }
  .top { display:flex; justify-content:space-between; gap:8px; align-items:center; }
  .badge { font-size:11px; padding:2px 7px; border-radius:999px; background:#20352b; color:#8fd3b0; }
  .badge.part { background:#2e2a1c; color:#e5c07b; } .badge.stage { background:#2a2438; color:#c4a7f5; } .badge.ending { background:#3b2323; color:#f4a3a3; }
  .id { font-size:11px; color:#7c8d81; }
  h3 { font-size:15px; margin:0; line-height:1.35; }
  .meta { font-size:12px; color:#9fb4a5; }
  .effect { margin:2px 0 0; font-size:13px; white-space:pre-line; }
  .extra { margin:0; font-size:12px; color:#a8b9ae; }
  .note { margin:0; font-size:12px; color:#819389; font-style:italic; }
  .hidden { display:none !important; }
</style></head><body>
<header>
  <h1>Arknights IS7 — Visual Gallery (沉沦者的黑流树海)</h1>
  <div class="bar">
    <div class="filters">
      <button data-f="all" class="active">All</button>
      <button data-f="collectible">Collectibles</button>
      <button data-f="part">Parts</button>
      <button data-f="stage">Stages</button>
      <button data-f="ending">Endings</button>
    </div>
    <input id="q" placeholder="Search name, effect, description…">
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
let filter = 'all';
function apply() {
  const term = q.value.trim().toLowerCase();
  let n = 0;
  for (const c of cards) {
    const ok = (filter === 'all' || c.dataset.type === filter) && (!term || c.dataset.search.includes(term));
    c.classList.toggle('hidden', !ok);
    if (ok) n++;
  }
  count.textContent = n + ' / ' + cards.length + ' items';
}
document.querySelectorAll('.filters button').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('.filters button').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); filter = b.dataset.f; apply();
}));
q.addEventListener('input', apply);
apply();
</script>
</body></html>'''
(DOCS / "gallery.html").write_text(gallery_html, encoding="utf-8")

print("Built database:", meta["counts"])
print("SQLite:", db_path)
