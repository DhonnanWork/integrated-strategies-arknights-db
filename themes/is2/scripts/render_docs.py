#!/usr/bin/env python3
"""Render readable Markdown docs for the IS2 database."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
J = ROOT / "data" / "json"
D = ROOT / "docs"
D.mkdir(parents=True, exist_ok=True)


def load(n):
    return json.loads((J / n).read_text(encoding="utf-8"))


def md(s):
    if s is None:
        return ""
    s = str(s).replace("|", "\\|").replace("\n", "<br>")
    s = s.replace("<br>", "<br>")
    return s.strip()


def cell(s, maxlen=None):
    s = md(s)
    if maxlen and len(s) > maxlen:
        s = s[:maxlen - 1] + "…"
    return s


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(x) for x in r) + " |")
    return "\n".join(out)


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
regions = load("regions.json")
nodes = load("node_types.json")
invest = load("investment.json")
meta = load("meta.json")

# ---------------------------------------------------------------------------
# 01 overview & mechanics
# ---------------------------------------------------------------------------
L = []
L.append("# IS2 傀影与猩红孤钻 / Phantom & Crimson Solitaire — Overview & Mechanics\n")
L.append("Primary source: **PRTS Wiki (Chinese)** — <https://prts.wiki/w/傀影与猩红孤钻> (archived 2026-12-26).\n")
L.append("## Identity\n")
L.append(table(["Field", "Value"], [
    ["Chinese name", "集成战略「傀影与猩红孤钻」"],
    ["English / subtitle", "**PHANTOM & CRIMSON SOLITAIRE**"],
    ["Internal theme id", "ro1 (IS2)"],
    ["CN release", "2022-01-05 16:00:00"],
    ["CN end / final update", "2022-09-01 03:59:59 (topic completed; 2022-08-01 final content update)"],
    ["2025 revival / rework", "2025-06-05 集成回顾：重返古堡 — difficulty raised to 15 progressive levels, +10 collectibles, +4 base hallucinations, 猩红剧目 and 幻觉融合 added"],
    ["Status", "已完结 (completed; still playable)"],
    ["Unlock condition", "Clear main story stage 3-8 (通关主线关卡3-8)"],
    ["Official theme site", "https://ak.hypergryph.com/is/crimsonsolitaire"],
]))
L.append("\n## Content counts (this archive)\n")
c = meta["counts"]
L.append(table(["Type", "Count"], [
    ["Events (事件)", c["events"]],
    ["Collectibles (收藏品)", f"{c['collectibles']} = {c['collectibles_numbered']} sequential No.001–238 + {c['collectibles_pcs']} PCS (剧团之密)"],
    ["Stages (关卡)", f"{c['stages']} = " + ", ".join(f"{k} {v}" for k, v in c["stages_by_code"].items())],
    ["Stages with 紧急作战 variants", c["stages_with_emergency"]],
    ["Endings", c["endings"]],
    ["Squads (分队)", c["squads"]],
    ["Plays (剧目)", f"{c['plays']} = {c['plays_normal']} normal + {c['plays_crimson']} crimson"],
    ["Tactical items (战术道具)", c["tactical_items"]],
    ["Hallucinations (幻觉)", f"{c['hallucinations_basic']} base + {c['hallucinations_fusions']} fusion combinations"],
    ["Deep Investigation cases (深入调查)", c["deep_investigation"]],
    ["Monthly squads (月度小队)", c["monthly_squads"]],
    ["Castle Notes levels (古堡笔记)", c["castle_note_levels"]],
    ["Backstage upgrade nodes (幕后筹备)", c["backstage_nodes"]],
    ["Illustrations (过往演出展览)", c["illustrations"]],
    ["Regions (区域)", c["regions"]],
]))
L.append("\n## Starting state (常规行动, default)\n")
L.append(table(["Stat", "Value"], [["目标生命值 (Life Points)", "4"], ["希望 (Hope)", "6"], ["源石锭 (Originium Ingots)", "8"], ["可携带干员数 (Squad size)", "6"]]))
L.append("\n- Starting exploration grants a 1-minute return-to-castle grace window before another expedition can begin.\n")
L.append("\n## Game modes\n")
L.append("- **常规行动 (Standard)**: main roguelike mode. Choose a difficulty (进阶式 after 重返古堡; legacy 三难度 before). Unlocks squads/collectibles and Castle Notes progression.")
L.append("- **月度小队 (Monthly squad)**: preset 3-operator squad, preset collectibles, restricted squads, mission + rewards. 8 squads Jan–Aug 2022; all returned after completion and playable anytime, but expired candle/reward claims no longer available.")
L.append("- **深入调查 (Deep Investigation)**: 12 special fixed-start investigation cases with unique goals, modifiers and rewards.\n")
L.append("\n## Difficulty (进阶式 / progression, after 2025 重返古堡)\n")
prog = [d for d in diff if d["mode"] == "progression"]
L.append(table(["Difficulty", "Level", "Additional modifiers", "Score multiplier"], [[cell(d["name"]), cell(d["level"]), cell(d["modifier"]), cell(d["score_multiplier"])] for d in prog]))
L.append("\n**Legacy difficulty (pre-rework)**\n")
leg = [d for d in diff if d["mode"] == "legacy"]
L.append(table(["Difficulty", "Initial collectibles", "Score multiplier"], [[cell(d["name"]), cell(d["modifier"]), cell(d["score_multiplier"])] for d in leg]))
L.append("\nDifficulty pre-unlock after rework: no 正式调查 clear → unlocked to 正式调查·3; 正式调查 clear → ·6; 直面灾厄 clear → ·9. Collectible unlocking only on 正式调查 or higher.\n")
L.append("\n## Squads (分队)\n")
L.append(table(["#", "Squad", "Effect", "Unlock condition"], [[s["id"], cell(s["name"]), cell(s["effect"]), cell(s["unlock"])] for s in squads]))
L.append("\nSquad ending medals: 舞会终场 / 滑稽喜剧 / 盛大揭幕 / 沉默之章 shown on squad selection once cleared with that squad.\n")
L.append("\n## Regions (区域)\n")
L.append("Five regular regions + one hidden region (Ⅵ 渴欲大厅).\n")
L.append(table(["Floor", "Region", "Time", "Base length", "Max branches", "Node layout", "Endings"], [
    [r["floor"], cell(r["name"]), r["time"], r["base_length"], r["max_branches"], cell(r["layout"]), cell(" / ".join(r["endings"]) or "—")] for r in regions
]))
for r in regions:
    L.append(f"- **{r['floor']} {r['name']}** — {r['description']} _Failure: {r['fail_text']}_")
L.append("\n## Node types\n")
L.append(table(["Node", "English", "Description"], [[cell(n["name_cn"]), cell(n["name_en"]), cell(n["description"])] for n in nodes]))
L.append("\n## Unique mechanics\n")
L.append("### 剧目 (Plays)\n")
L.append("A play is a one-time conditional buff triggered at a later node; only 1 play may be held at a time, and a newly obtained play can replace the current one. The next node where its condition can trigger shows “预定上演”. In 正式调查·6+ a node can host a **猩红剧目 (Crimson Play)**: an unfavorable effect paired with a better reward than its normal version. All obtained plays are recorded in 猩红珍藏 → 活页剧目集 (13 normal + 13 crimson).\n")
L.append("### 战术道具 (Tactical items)\n")
L.append("Carry at most 1 type of tactical item (may provide multiple deploys); can replace on obtaining a new one. All obtained items are recorded in 猩红珍藏 → 战术道具箱 (6 total). Lists are in `docs/06_theme_systems.md`.\n")
L.append("### 幻觉 (Hallucinations)\n")
L.append("At 正式调查·1+ entering a region may apply a hallucination affecting only that region, shown as an adjective prefix over the region name. Probability increases deeper in the run. At ·2+ two hallucinations can stack; at ·8+ new hallucinations appear; at ·11+ certain pairs trigger **幻觉融合 (fusion)** and add an extra effect. See `docs/06_theme_systems.md` for all 13 base hallucinations + 7 fusions.\n")
L.append("### 前瞻性投资系统 (Prospective Investment System)\n")
L.append(invest["description"] + "\n")
L.append(table(["Highest historical deposit", "Invest reward"], [[t["amount"], cell(t["reward"])] for t in invest["thresholds"]]))
L.append(f"\n- Balance cap: {invest['max_balance']}. {invest['withdrawal']}\n")
L.append("### 随机直升 (Random direct promotion)\n")
L.append("Recruitment vouchers obtained later in a run may carry the **SELECTED** mark; those vouchers randomly pick several operators who join already promoted.\n")
L.append("### 古堡笔记 (Castle Notes) & 幕后筹备 (Backstage)\n")
L.append("- Collect **蜡烛 (Candles)** to raise Castle Notes level and claim rewards (155 levels, max Lv155). Score = cleared floors (0/30/80/150/270/400/550) + steps×1 + normal battles×10 + recruits×2 + items×5 (collectibles, single plays, tactical items) + boss battles×30 + elite battles×20, then × difficulty multiplier. Default score→candle is 1:1, up to +20% via Backstage.\n")
L.append("- Every 10 candles also grants 1 **昏暗的灵感 (Dim Inspiration)**, spent permanently in **幕后筹备** to light upgrade nodes (45 nodes: preference nodes + talent nodes unlocked by lighting all tier nodes). Backstage effects apply only to 常规行动.\n")
L.append("- **古堡笔记奖励**: full 155-level list in `data/json/castle_notes.json` / `data/csv/castle_notes.csv`. Special rewards include 暮落 (Lv25), 头像“猩红剧团”/“傀影常在” (Lv58/65), 古堡印象家具收藏包一/二 (Lv80/110), 傀影动态时装“焦点” (Lv95), 主题家具“终幕之告” (Lv125), 首页场景“残垣” (Lv140).\n")
L.append("### 蚀刻章套组 / 音乐鉴赏\n")
L.append("Main page also has medal set and music gallery sections; archived raw wikitext is in `raw/傀影与猩红孤钻.wiki`. Music track list was not separately structured.\n")
L.append("\n## Source URLs\n")
for k, v in meta["source_urls"].items():
    L.append(f"- {k}: <{v}>")
(D / "01_overview_mechanics.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# 02 endings
# ---------------------------------------------------------------------------
L = ["# Endings (结局) — IS2 Phantom & Crimson Solitaire\n",
     "Four endings. Three of them require specific conditions; see the unlock steps below. Source: PRTS main page sections 结局 / 区域 and individual stage pages.\n"]
L.append(table(["#", "CN name", "EN name", "Function", "Final Boss", "Final Stage", "Basic condition"], [
    [e["id"], cell(e["name_cn"]), cell(e["name_en"]), e["function"], cell(e["boss"]), cell(e["stage"]), cell(e["condition"])] for e in endings
]))
L.append("")
for e in endings:
    L.append(f"## Ending {e['id']}: {e['name_cn']} ({e['name_en']})\n")
    L.append(f"- **Function id:** `{e['function']}`")
    L.append(f"- **Final boss:** {e['boss']}")
    L.append(f"- **Final stage:** [{e['stage']}](<{e['stage_url']}>)")
    L.append(f"- **Clear condition:** {e['condition']}")
    L.append(f"- **Tagline:** {e['tagline']}")
    L.append(f"- **Ending text:** {e['terminal_text']}")
    L.append(f"- **CG file:** `{e['image_file']}` → `assets/images/endings/ending_{e['id']}.jpg` (if downloaded)")
    if e["key_collectibles"]:
        L.append("- **Key collectibles:** " + ", ".join(f"{n} (No.{i})" if i else n for n, i in zip(e["key_collectibles"], e["key_collectible_ids"])))
    L.append("- **Unlock / route steps:**")
    for i, st in enumerate(e["unlock_steps"], 1):
        L.append(f"  {i}. {st}")
    L.append("")
L.append("## Ending dependency flow\n")
L.append("```")
L.append("Ending 1 舞会终场 (ISW-DF 覆水难收, boss 卢西恩“猩红血钻”)")
L.append("   │  clear on 正式调查+")
L.append("   ├─▶ Ending 2 滑稽喜剧: event 解脱？ → 残破的玩偶 → ISW-DF 别无所求 (boss 伤心的大锁)")
L.append("   │        │  clear on 正式调查+")
L.append("   │        └─▶ Ending 3 盛大揭幕: 赴宴 → 替罪领巾 → 替补演员 → 追随者集会 → 恍悟 → ISW-DF 诸事不顺 (boss “剧团喉舌”)")
L.append("   │")
L.append("   └─ (Content Expansion II, clear any ending on 正式调查+)")
L.append("            Ending 4 沉默之章: 别打扰他们 → ISW-SP 自缚 → 死囚之舞 → 复仇剧 → ISW-SP 观察 → 初幕 → ISW-DF 再启新篇 (boss “剧作家”)")
L.append("```\n")
L.append("Note: Ending 1 and 2 cards both state “未持有【恍悟】和【初幕】”; holding 恍悟 changes the Ⅴ-layer boss stage to ISW-DF 诸事不顺 (Ending 3), holding 初幕 changes it to ISW-DF 再启新篇 (Ending 4).\n")
(D / "02_endings.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# 03 events
# ---------------------------------------------------------------------------
L = ["# Events (不期而遇 / 特殊节点) — All 45 events with options and outcomes\n",
     "Source: <https://prts.wiki/w/傀影与猩红孤钻/事件一览>. Floors are the region numerals in which the event can appear (Ⅰ 迷雾歧途 … Ⅵ 渴欲大厅). Types: 不期而遇 (default), 安全的角落, 幕间余兴, 古堡馈赠. Events 41–43 and 45 have no floor restriction listed on PRTS (special/extra events).\n"]
# summary table
srows = []
for e in events:
    srows.append([e["id"], cell(e["title"]), cell(e["type"]), cell(e["floors"] or "—"), len(e["options"]), len(e["outcomes"])])
L.append(table(["#", "Event", "Type", "Floors", "Initial options", "Outcome scenes"], srows))
L.append("\n---\n")
for e in events:
    L.append(f"## {e['id']}. {e['title']}\n")
    L.append(f"`{e['key']}` · **Type:** {e['type']} · **Floors:** {e['floors'] or '— (any/special)'} · [PRTS](<{e['source_url']}>)\n")
    if e["description"]:
        L.append(f"> {e['description']}\n")
    for n in e["notes"]:
        L.append(f"- ℹ️ {n}")
    if e["notes"]:
        L.append("")
    L.append("**Initial options**\n")
    opt_rows = []
    for i, o in enumerate(e["options"], 1):
        lab = o["label"] or "_(result marker)_"
        opt_rows.append([i, cell(lab), cell(o["icon"]), cell(o["mode"]), cell(o["result"]), cell(o["extra"] or ""), cell(o["dest"])])
    L.append(table(["#", "Option", "Icon", "Mode", "Result", "Extra", "Dest"], opt_rows))
    L.append("\n**Outcome scenes**\n")
    for oi, oc in enumerate(e["outcomes"], 1):
        L.append(f"{oi}. **[{oc['scene']}]** {oc['text'] or '_(no text)_'}")
        for o in oc["options"]:
            lab = o["label"] if o["label"] else ""
            res = o["result"]
            extra = f" ({o['extra']})" if o["extra"] else ""
            dest = f" → dest {o['dest']}" if o["dest"] else ""
            if lab and res:
                L.append(f"   - `{lab}` — {res}{extra}{dest}")
            elif res:
                L.append(f"   - {res}{extra}{dest}")
            elif lab:
                L.append(f"   - `{lab}`{dest}")
    L.append("")
(D / "03_events.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# 04 collectibles
# ---------------------------------------------------------------------------
L = ["# Collectibles (收藏品 / 长生者宝盒) — All 245 items\n",
     "Source: <https://prts.wiki/w/傀影与猩红孤钻/长生者宝盒>. Rarity codes: 0 = low (shop 8 ingots), 1 = mid (12), 2 = high (16); items flagged `noshop` never appear in 诡意行商. 238 sequential IDs + 7 PCS (剧团之密) special collectibles. `condition` = unlock condition in the archive; `acquisition` = in-run method where documented.\n"]
# summary by section
from collections import Counter, OrderedDict
sec_order = []
for it in cols:
    if it["section"] not in sec_order:
        sec_order.append(it["section"])
srows = []
for sec in sec_order:
    items = [c for c in cols if c["section"] == sec]
    rc = Counter(x["rarity"] for x in items)
    srows.append([cell(sec), len(items), rc.get("0", 0), rc.get("1", 0), rc.get("2", 0)])
L.append(table(["Section", "Count", "Rarity 0", "Rarity 1", "Rarity 2"], srows))
L.append("")
for sec in sec_order:
    items = [c for c in cols if c["section"] == sec]
    title = sec
    L.append(f"## {title} ({len(items)})\n")
    rows = []
    for it in items:
        acq = it["acquisition"]
        cond = it["condition"]
        extra = " ".join(x for x in [("获取: " + acq) if acq else "", ("条件: " + cond) if cond else ""] if x) or "—"
        flags = []
        if it["price"]:
            flags.append(f"{it['price']}锭")
        if it["badge"]:
            flags.append(it["badge"])
        rows.append([it["id"], f"**{cell(it['name'])}**", it["rarity"], cell(it["effect"]), cell(it["description"]), cell(extra), cell(", ".join(flags) or "—")])
    L.append(table(["ID", "Name", "Rar.", "Effect", "Description", "Acquisition / Condition", "Shop/Flags"], rows))
    L.append("")
(D / "04_collectibles.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# 05 stages
# ---------------------------------------------------------------------------
L = ["# Stages (关卡) — All 54 IS2 stages with enemy lists and emergency intel\n",
     "Source: <https://prts.wiki/w/关卡一览/活动关卡#傀影与猩红孤钻> plus individual stage pages. Enemy counts in parentheses come from <https://prts.wiki/w/傀影与猩红孤钻/关卡敌人数量速查> (base count without 鸭爵/高普尼克/流泪小子/圆仔; black normal / red emergency when different).\n"]
# index table
irows = []
for s in stages:
    irows.append([cell(s["category"]), cell(s["floor"] or "—"), cell(s["title"]), s["id"], cell(s["enemy_count"]), cell(s["quick_enemy_count"] or "—"), cell(s["map_size"]), len(s["enemies"]), len(s["emergency"])])
L.append(table(["Category", "Floor", "Stage", "Stage id", "Enemies (page)", "Quick count", "Map", "Enemy types", "Emergency variants"], irows))
L.append("")
cat_order = ["一般作战 / 紧急作战", "险路恶敌", "鸭爵表演", "特殊挑战"]
for cat in cat_order:
    items = [s for s in stages if s["category"] == cat]
    L.append(f"\n# {cat} ({len(items)} stages)\n")
    for s in items:
        L.append(f"## {s['title']}\n")
        L.append(f"- **Code / Name:** {s['code']} · {s['name']}  |  **Stage id:** `{s['id']}`  |  **Floor:** {s['floor'] or '—'}  |  **Expansion:** {s['dlc'] or 'launch'}  |  [PRTS](<{s['source_url']}>)")
        L.append(f"- **Deploy limit:** {s['deploy_limit']}  |  **Initial COST:** {s['initial_cost']}  |  **COST cap:** {s['cost_limit']}  |  **Life points:** {s['life_points']}  |  **Enemy count:** {s['enemy_count']} (quick check: {s['quick_enemy_count'] or '—'})  |  **Map size:** {s['map_size']}  |  **Min time:** {s['min_time']}")
        if s.get("battle_event"):
            L.append(f"- **Triggered by event:** {s['battle_event']} (floors {s.get('battle_event_floors') or '—'})")
        if s["desc"]:
            L.append(f"- **Description:** {s['desc']}")
        if s["intel"]:
            L.append(f"- **Intel (normal):** {s['intel']}")
        if s["special_terrain"]:
            L.append(f"- **Special terrain:** {s['special_terrain']}")
        if s["emergency"]:
            for em in s["emergency"]:
                L.append(f"- **{em['subtype']}** (difficulty `{em['difficulty']}`): {em.get('desc', '')}" + (f" — Intel: {em.get('intel')}" if em.get("intel") else "") + (f" — Terrain: {em.get('special_terrain')}" if em.get("special_terrain") else ""))
        if s["enemies"]:
            L.append("\n**Enemies**\n")
            erows = []
            for i, en in enumerate(s["enemies"], 1):
                st = "; ".join(f"{k}={v}" for k, v in en["stats"].items()) if en["stats"] else ""
                erows.append([i, cell(en["name"]), cell(en["count"]), cell(en["min_count"] or "—"), cell(en["level"]), cell(st or "—")])
            L.append(table(["#", "Enemy", "Count", "Min count", "Level", "Extra stats"], erows))
        if s["devices"]:
            L.append("\n**Devices / 装置**\n")
            for d in s["devices"]:
                L.append(f"- {d['name']} (Lv {d['level']}, deploy x{d['deploy_count']}): {d['skill']}")
        if s.get("device_names_from_set"):
            L.append(f"- **Map device (semantic #set):** {s['device_names_from_set']}")
        if s["summon_sequences"]:
            L.append("\n**Summon sequences**\n")
            for k, v in s["summon_sequences"].items():
                L.append(f"- **{k}:** {v}")
        L.append("")
(D / "05_stages.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# 06 theme systems
# ---------------------------------------------------------------------------
L = ["# Theme systems — Plays, Tactical Items, Hallucinations, Deep Investigation, Monthly Squads, Castle Notes, Backstage, Illustrations, Difficulties\n"]
L.append("## Plays (活页剧目集)\n")
L.append(f"### Normal plays ({len([p for p in plays if p['kind']=='normal'])})\n")
L.append(table(["#", "Play", "EN", "Effect", "Flavor"], [[p["index"], cell(p["name_cn"]), cell(p["name_en"]), cell(p["effect"]), cell(p["description"])] for p in plays if p["kind"] == "normal"]))
L.append(f"\n### Crimson plays ({len([p for p in plays if p['kind']=='crimson'])})\n")
L.append("Only appear at 正式调查·6+. Trigger probability after clearing a battle by floor: Ⅰ 50%, +5% per floor thereafter; an emergency operation has 50% chance to yield a play and it is always crimson. Each crimson play has a drawback and a higher reward.\n")
L.append(table(["#", "Play", "EN", "Effect", "Flavor"], [[p["index"], cell(p["name_cn"]), cell(p["name_en"]), cell(p["effect"]), cell(p["description"])] for p in plays if p["kind"] == "crimson"]))
L.append("\n## Tactical items (战术道具箱)\n")
L.append(table(["#", "Item", "Device", "Effect", "Icon file"], [[t["id"], cell(t["name"]), cell(t["device"]), cell(t["effect"]), t["icon_file"]] for t in tactical]))
L.append("\n## Hallucinations (幻觉报告册)\n")
L.append(f"### Base hallucinations ({len(hall['basic'])})\n")
L.append(table(["Hallucination", "Effect", "Description", "Notes"], [[cell(h["name"]), cell(h["effect"]), cell(h["description"]), cell("; ".join(h["notes"]) or "—")] for h in hall["basic"]]))
L.append("\n### Fusion hallucinations (幻觉融合, 正式调查·11+)\n")
L.append(table(["Components", "Fusion", "Effect", "Description", "Notes"], [[cell(" + ".join(f["components"])), cell(f["name"]), cell(f["effect"]), cell(f["description"]), cell("; ".join(f["notes"]) or "—")] for f in hall["fusions"]]))
L.append("\n## Deep Investigation (深入调查, 12 cases)\n")
for d in deep:
    L.append(f"### #{d['id']} {d['title']}\n")
    L.append(f"_{d['description']}_\n")
    L.append(f"- **Initial state:** Life {d['initial'].get('life_points','')} / Hope {d['initial'].get('hope','')} / Ingots {d['initial'].get('originium_ingots','')} / Squad size {d['initial'].get('squad_size','')}")
    L.append(f"- **Investigation goal:** {d['goal']}")
    L.append(f"- **Initial recruitment & operators:** {d['initial_recruitment']}" + (f" → operators: {', '.join(d['operators'])}" if d["operators"] else ""))
    L.append(f"- **Initial collectibles:** {d['initial_collectibles'] or '—'}")
    L.append(f"- **Allowed squads:** {', '.join(d['allowed_squads']) or '—'}")
    L.append(f"- **Special environment:** {d['special_environment'] or '—'}")
    L.append(f"- **Rewards:** " + ", ".join(f"{r['name']} ×{r['count'] or 1}" for r in d["rewards"]))
    L.append(f"- **Source:** <{d['source_url']}>")
    L.append("")
L.append("## Monthly Squads (月度小队, 8)\n")
for m in monthly:
    L.append(f"### {m['title']}\n")
    L.append(f"_{m['description']}_\n")
    L.append(f"- **Members:** {', '.join(m['members'])}")
    L.append(f"- **Initial collectibles:** " + ", ".join(f"{c['name']} (No.{c['id']}, rarity {c['rarity']}) — {c['effect']}" for c in m["initial_collectibles"]))
    L.append(f"- **Squad restrictions:** {', '.join(m['squad_restrictions'])}")
    L.append(f"- **Mission:** {m['mission']}")
    L.append(f"- **Rewards:** " + ", ".join(f"{r['name']} ×{r['count']}" for r in m["rewards"]))
    L.append(f"- **Source:** <{m['source_url']}>")
    L.append("")
L.append("## Castle Notes (古堡笔记) — reward levels\n")
L.append(f"{len(castle['levels'])} levels. Phases: " + "; ".join(f"{p['phase']} Lv{p['level_from']}–{p['level_to']}" for p in castle["phases"]) + ". Full table: `data/json/castle_notes.json` / `data/csv/castle_notes.csv`.\n")
L.append("Special reward levels:\n")
sp = [l for l in castle["levels"] if l.get("special_reward")]
L.append(table(["Level", "Reward", "Count", "EXP"], [[l["level"], cell(l["reward"]), cell(l["count"]), cell(l["exp_required"])] for l in sp]))
L.append("\n## Backstage (幕后筹备) — 45 upgrade nodes\n")
L.append(table(["Type", "Group", "Tier", "Name", "Effect", "Cost (昏暗的灵感)"], [[b["type"], b["group"] or "—", b["tier"], cell(b["name"]), cell(b["effect"]), b["cost"]] for b in backstage["nodes"]]))
L.append("\n## Illustrations (过往演出展览, 41)\n")
L.append("2 main-menu illustrations (marked tv), 35 event illustrations, 4 ending illustrations.\n")
L.append(table(["#", "Title", "Type", "Image file", "Text"], [[i["id"], cell(i["title"]), "Main menu" if i["is_main_illustration"] else "Illustration", i["image_file"], cell(i["description"])] for i in illus]))
L.append("\n## Difficulties\n")
L.append(table(["Mode", "Name", "Level", "Modifier", "Score multiplier"], [[d["mode"], cell(d["name"]), cell(d["level"]), cell(d["modifier"]), cell(d["score_multiplier"])] for d in diff]))
(D / "06_theme_systems.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# 07 quick reference
# ---------------------------------------------------------------------------
L = ["# Quick Reference — IS2 傀影与猩红孤钻\n"]
L.append("## Counts\n")
L.append(table(["Thing", "Count", "Where"], [
    ["Collectibles", "245 (238 numbered + 7 PCS)", "data/json/collectibles.json · docs/04_collectibles.md"],
    ["Events", "45", "data/json/events.json · docs/03_events.md"],
    ["Event options (initial)", "100", "data/csv/event_options.csv"],
    ["Event outcome scenes", "122", "data/csv/event_outcomes.csv"],
    ["Stages", "54 (36 NO / 9 DF / 4 DU / 5 SP)", "data/json/stages.json · docs/05_stages.md"],
    ["Emergency variants", "36 (all ISW-NO)", "data/csv/stage_emergency.csv"],
    ["Endings", "4", "data/json/endings.json · docs/02_endings.md"],
    ["Squads", "10", "data/json/squads.json"],
    ["Plays", "26 (13 normal + 13 crimson)", "data/json/plays.json"],
    ["Tactical items", "6", "data/json/tactical_items.json"],
    ["Hallucinations", "13 base + 7 fusion", "data/json/hallucinations.json"],
    ["Deep Investigation", "12", "data/json/deep_investigation.json"],
    ["Monthly squads", "8", "data/json/monthly_squads.json"],
    ["Castle Notes levels", "155", "data/json/castle_notes.json"],
    ["Backstage nodes", "45", "data/json/backstage.json"],
    ["Illustrations", "41", "data/json/illustrations.json"],
]))
L.append("\n## Ending quick lookup\n")
L.append(table(["Ending", "Boss", "Stage", "Key pickup / trigger"], [
    ["1 舞会终场", "卢西恩，“猩红血钻”", "ISW-DF 覆水难收", "No 恍悟/初幕; clear Ⅴ layer"],
    ["2 滑稽喜剧", "伤心的大锁", "ISW-DF 别无所求", "Clear Ending 1 (正式调查+); 解脱？ → 残破的玩偶; optional 疯狂玩偶 → 无用的剪刀, 解脱 → 空白遗书"],
    ["3 盛大揭幕", "“剧团喉舌”", "ISW-DF 诸事不顺", "Clear Ending 2; 赴宴 → 替罪领巾; Ⅲ层险路恶敌 → 替补演员; 追随者集会 → 恍悟; pass Ⅴ with 恍悟"],
    ["4 沉默之章", "“剧作家”", "ISW-DF 再启新篇", "Expansion II; any ending on 正式调查+; 别打扰他们 → ISW-SP 自缚 → 死囚之舞; 复仇剧 → ISW-SP 观察 → 初幕; pass Ⅴ with 初幕"],
]))
L.append("\n## Key collectibles\n")
L.append(table(["ID", "Name", "Condition / acquisition", "Effect"], [[c["id"], cell(c["name"]), cell((c["condition"] + " / " + c["acquisition"]).strip(" /")), cell(c["effect"])] for c in cols if c["id"] in ("198", "207", "208", "209", "210", "211", "212", "213", "214", "215", "216", "217", "218", "219", "220")]))
L.append("\n## Enemy-count quick sheet (关卡敌人数量速查)\n")
L.append("Base enemy count without 鸭爵 / 高普尼克 / 流泪小子 / 圆仔. In 险路恶敌, 鸭爵与雇员 and 特殊挑战 stages these do not randomly spawn.\n")
qr = []
for s in stages:
    if s["quick_enemy_count"]:
        qr.append([cell(s["code"]), cell(s["name"]), cell(s["floor"] or "—"), cell(s["quick_enemy_count"])])
L.append(table(["Code", "Stage", "Floor", "Base count"], qr))
L.append("\n## Stage index by floor\n")
for fl in ["Ⅰ", "Ⅱ", "Ⅲ", "Ⅳ", "Ⅴ", "Ⅵ", "—"]:
    items = [s for s in stages if (s["floor"] or "—") == fl]
    if not items:
        continue
    L.append(f"- **Floor {fl}:** " + "; ".join(f"{s['title']} (`{s['id']}`, {s['category']})" for s in items))
L.append("\n## Special event → battle mapping\n")
L.append(table(["Battle stage", "Stage id", "Trigger event", "Event floors", "Category"], [[cell(s["title"]), s["id"], cell(s.get("battle_event", "")), cell(s.get("battle_event_floors", "")), cell(s["category"])] for s in stages if s.get("battle_event")]))
L.append("\n## Regions quick table\n")
L.append(table(["Floor", "Region", "Base length", "Max branches", "Layout", "Endings"], [[r["floor"], r["name"], r["base_length"], r["max_branches"], cell(r["layout"]), cell(" / ".join(r["endings"]) or "—")] for r in regions]))
L.append("\n## Investment thresholds\n")
L.append(table(["Deposit", "Reward"], [[t["amount"], cell(t["reward"])] for t in invest["thresholds"]]))
L.append("\n## File map\n")
L.append("- `data/json/` — structured data (meta, events, collectibles, stages, endings, squads, plays, tactical_items, hallucinations, deep_investigation, monthly_squads, castle_notes, backstage, illustrations, difficulties, regions, node_types, investment)")
L.append("- `data/csv/` — matching CSVs")
L.append("- `raw/` — archived PRTS wikitext + rendered HTML + meta JSON for every fetched page")
L.append("- `assets/images/` — collectible icons, stage maps, ending CGs, play/tactical/squad icons, illustrations + `manifest.json`")
L.append("- `docs/` — this set of docs")
(D / "07_quick_reference.md").write_text("\n".join(L) + "\n", encoding="utf-8")

print("docs written:", [p.name for p in sorted(D.glob("*.md"))])
