import json, csv, pathlib, sys, collections, re, shutil
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from parse_collectibles import parse_collectibles
from parse_coins import parse_coins
from parse_events import parse_all_events
from parse_stages import parse_all_stages
from parse_endings import parse_endings
from parse_suishi import parse_presences
from parse_systems import (parse_regions, parse_squads, parse_deep_exploration, parse_visitors,
                           parse_nodes, parse_knowledge, parse_merchant_dialogue, parse_quickcheck)
from wiki_utils import sv, clean_wiki, extract_section, find_templates

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT/'data'/'json'; CSV = ROOT/'data'/'csv'; DOCS = ROOT/'docs'; IMG = ROOT/'assets'/'images'
for d in (DATA, CSV, DOCS, IMG): d.mkdir(parents=True, exist_ok=True)

def write_json(name, obj):
    (DATA/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')
def write_csv(name, rows, fields):
    with (CSV/name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: ('; '.join(str(x) for x in r.get(k)) if isinstance(r.get(k), list) else json.dumps(r.get(k), ensure_ascii=False) if isinstance(r.get(k), dict) else r.get(k, '')) for k in fields})
def esc(s):
    return str(s).replace('|', '\\|').replace('\n', '<br>')

# ---------------- parse ----------------
collectibles, badge_map = parse_collectibles()
coins_data = parse_coins()
coins = coins_data['coins']
events, agent_events = parse_all_events()
for e in agent_events:
    e['prts_url'] = 'https://prts.wiki/w/岁的界园志异/事件一览/代理人#' + e['title']
all_events = events + agent_events
stages, stage_meta, missing_meta = parse_all_stages()
endings = parse_endings()
presences = parse_presences()
regions = parse_regions()
squads = parse_squads()
deep = parse_deep_exploration()
visitors = parse_visitors()
nodes = parse_nodes()
knowledge = parse_knowledge()
merchant = {'yiyu': parse_merchant_dialogue('岁的界园志异__易与.wiki'),
            'guiyi': parse_merchant_dialogue('岁的界园志异__诡意行商.wiki')}
quick = parse_quickcheck()

# resolve deep exploration collectible IDs to names
cmap = {c['id']: c for c in collectibles}
for e in deep['entries']:
    for ic in e.get('initial_collectibles_list', []):
        if ic.get('id') and ic['id'] in cmap:
            ic['name'] = cmap[ic['id']]['name']
        elif ic.get('id') and not ic.get('name'):
            ic['name'] = ic['id']
    # simplify text fields remove leading style leftover just in case
# human-readable aliases for quickcheck keys (already full titles), attach to stage records
for s in stages:
    s['quickcheck_enemy_base'] = quick['enemy_count_base'].get(s['title'], '')
    s['quickcheck_enemy_with_extra18'] = quick['enemy_count_with_extra18'].get(s['title'], '')
    s['quickcheck_diaochang'] = quick['diaochang_count'].get(s['title'], '')

# ---------------- image manifest decoration ----------------
manifest_path = IMG/'manifest.json'
image_manifest = json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else []
man = {(m['type'], str(m['id'])): m for m in image_manifest}
for c in collectibles:
    m = man.get(('collectible', c['id']))
    c['image_path'] = m['path'] if m and m.get('ok') else f'assets/images/collectibles/{c["id"]}.png'
    c['image_url'] = m['source_url'] if m else f'https://torappu.prts.wiki/assets/roguelike_topic_itempic/{c["iconId"]}.png'
for c in coins:
    m = man.get(('coin', c['id']))
    c['image_path'] = m['path'] if m and m.get('ok') else f'assets/images/coins/{c["id"]}.png'
    c['image_url'] = m['source_url'] if m else f'https://torappu.prts.wiki/assets/roguelike_topic_itempic/{c["id"]}.png'
for s in stages:
    m = man.get(('stage', s['id']))
    s['image_path'] = m['path'] if m and m.get('ok') else (f'assets/images/stages/{s["id"]}.jpg' if s['id'] else '')
    s['image_url'] = m['source_url'] if m else (f'https://torappu.prts.wiki/assets/map_preview/{s["id"]}.png' if s['id'] else '')
for e in endings:
    m = man.get(('ending', str(e['id'])))
    e['image_path'] = m['path'] if m and m.get('ok') else f'assets/images/endings/ending_{e["id"]}.jpg'
    e['image_url'] = m['source_url'] if m else ''
for p in presences:
    m = man.get(('presence', p['iconId']))
    p['image_path'] = m['path'] if m and m.get('ok') else f'assets/images/presences/{p["iconId"]}.png'
    p['image_url'] = m['source_url'] if m else ''

# ---------------- meta ----------------
event_types = dict(collections.Counter(e['type'] for e in all_events))
stage_categories = dict(collections.Counter(s['category'] for s in stages))
stage_floors = dict(collections.Counter(s['floor_name'] or '无层级（特殊关卡表）' for s in stages))
dlc_counts = dict(collections.Counter((s['dlc_label'] or '基础') for s in stages))
unique_enemies = sorted({e['name'] for s in stages for e in s['enemies']})
meta = {
    'theme_cn': '岁的界园志异',
    'theme_en': "Sui's Garden of Grotesqueries",
    'theme_en_wiki_subtitle': "SUI'S GARDEN OF GROTESQUERIES",
    'abbrev': 'IS6 / IS#6',
    'game_asset_prefix': 'rogue_5',
    'cn_release': '2025-07-15 16:00:00',
    'cn_end': '2026-03-10 16:00:00',
    'updates': [
        {'date': '2025-07-15', 'label': '正式上线'},
        {'date': '2025-10-16', 'label': '内容拓展·Ⅰ：无中生有'},
        {'date': '2026-01-24', 'label': '内容拓展·Ⅱ：落子无悔'},
        {'date': '2026-03-10', 'label': '最终更新 / 内容拓展Ⅲ：深入探索（结局与主题完结）'},
    ],
    'unlock': '通关主线关卡 3-8',
    'sources': {
        'primary': 'PRTS Wiki 中文 (https://prts.wiki)',
        'api': 'https://prts.wiki/api.php (action=parse&prop=wikitext|text, action=query&list=allpages)',
        'pages': [
            'https://prts.wiki/w/岁的界园志异',
            'https://prts.wiki/w/岁的界园志异/事件一览',
            'https://prts.wiki/w/岁的界园志异/事件一览/代理人',
            'https://prts.wiki/w/岁的界园志异/珍玩集册',
            'https://prts.wiki/w/岁的界园志异/藏钱木盒',
            'https://prts.wiki/w/岁的界园志异/见字图册',
            'https://prts.wiki/w/岁的界园志异/深入探索',
            'https://prts.wiki/w/岁的界园志异/游览者列表',
            'https://prts.wiki/w/岁的界园志异/易与',
            'https://prts.wiki/w/岁的界园志异/诡意行商',
            'https://prts.wiki/w/岁的界园志异/雕伥速查',
            'https://prts.wiki/w/岁的界园志异/关卡敌人数量速查',
            'https://prts.wiki/w/关卡一览/活动关卡',
        ],
    },
    'counts': {
        'events': len(all_events), 'events_main': len(events), 'agent_event_pages': len(agent_events),
        'events_by_type': event_types,
        'event_scenes': sum(e['scene_count'] for e in all_events),
        'event_options': sum(e['option_count'] for e in all_events),
        'collectibles': len(collectibles),
        'coins': len(coins), 'coin_qualities': len(coins_data['coin_quality']['qualities']),
        'coin_types': len(coins_data['coin_quality']['types']),
        'stages': len(stages),
        'stage_categories': stage_categories, 'stage_floors': stage_floors, 'stage_dlc': dlc_counts,
        'stage_enemy_rows': sum(len(s['enemies']) for s in stages),
        'unique_enemies': len(unique_enemies),
        'stage_devices': sum(len(s['devices']) for s in stages),
        'endings': len(endings), 'ending_story_parts': sum(len(e['story_parts']) for e in endings),
        'presences': len(presences), 'squads': len(squads), 'regions': len(regions),
        'deep_exploration_entries': deep['count'], 'visitors': visitors['count'],
        'images_manifest': len(image_manifest),
        'images_ok': sum(1 for m in image_manifest if m.get('ok')),
    },
    'snapshot_date': '2026-12-26',
    'notes': '以 PRTS Wiki 2026-12-26 抓取版本为准；主题已完结更新，但 PRTS 页面仍可能有编辑修正。岁时「卯律」「申铸」等中文数值以 PRTS 当前显示为准。',
    'raw_archive': 'raw/pages/ (key pages and templates), raw/stages/ (all 97 stage pages)',
    'image_manifest': 'assets/images/manifest.json',
}
meta['counts']['images_by_type'] = dict(collections.Counter(m['type'] for m in image_manifest if m.get('ok')))

# ---------------- write JSON ----------------
write_json('meta.json', meta)
write_json('collectibles.json', collectibles)
write_json('coins.json', {'coins': coins, **{k: v for k, v in coins_data.items() if k != 'coins'}})
write_json('events.json', all_events)
write_json('stages.json', stages)
write_json('endings.json', endings)
write_json('presences.json', presences)
write_json('regions.json', regions)
write_json('squads.json', squads)
write_json('deep_exploration.json', deep)
write_json('visitors.json', visitors)
write_json('nodes.json', nodes)
write_json('knowledge.json', knowledge)
write_json('merchants.json', merchant)
write_json('quickcheck.json', quick)
write_json('enemies.json', unique_enemies)
write_json('systems.json', {
    'coins': coins_data, 'presences': presences, 'regions': regions, 'squads': squads,
    'deep_exploration': deep, 'visitors': visitors, 'nodes': nodes, 'knowledge': knowledge,
    'merchants': merchant, 'quickcheck': quick,
    'main_mechanics_text': clean_wiki(extract_section((ROOT/'raw/pages/岁的界园志异.wiki').read_text(encoding='utf-8'), '本主题下的独特机制与机制调整'), keep_popup=True),
})

# ---------------- CSV ----------------
write_csv('collectibles.csv', collectibles, ['id','name','rarity','rarity_name','category','price','price2','currency','currency2','effect','description','condition','acquisition','note','badges','iconId','image_path','image_url','prts_url'])
write_csv('coins.csv', coins, ['id','name','coin_type','rarity','category','price_silver','price_life','effect','description','condition','acquisition','note','badges','image_path','image_url','prts_url'])
write_csv('coin_qualities.csv', coins_data['coin_quality']['qualities'], ['name','iconId','effect'])
write_csv('events.csv', all_events, ['key','title','type','floors','description','scene_count','option_count','prts_url'])
write_csv('event_options.csv', [
    {'event_key': e['key'], 'event_title': e['title'], 'event_type': e['type'], 'scene_index': s['index']+1,
     'scene_title': s['title'], 'option_index': i+1, 'option_type': o['type'], 'label': o['label'],
     'result': o['result'], 'extra': o['extra'], 'dest': o['dest'], 'dest_scene': o.get('dest_scene',''),
     'collection_id': o['collection_id'], 'item_name': o['item_name'], 'sub_choices': o['sub_choices']}
    for e in all_events for s in e['scenes'] for i, o in enumerate(s['options'])
], ['event_key','event_title','event_type','scene_index','scene_title','option_index','option_type','label','result','extra','dest','dest_scene','collection_id','item_name','sub_choices'])
write_csv('event_scenes.csv', [
    {'event_key': e['key'], 'event_title': e['title'], 'event_type': e['type'], 'floors': e['floors'],
     'scene_index': s['index']+1, 'scene_id': s['id'], 'scene_title': s['title'], 'image': s['image'],
     'is_initial': s['index']==0, 'description': s['description'], 'edesc': s['edesc'], 'option_count': len(s['options'])}
    for e in all_events for s in e['scenes']
], ['event_key','event_title','event_type','floors','scene_index','scene_id','scene_title','image','is_initial','description','edesc','option_count'])
write_csv('stages.csv', [
    {**{k: s[k] for k in ('title','code','name','id','category','floor','floor_name','dlc_label','bullseye','stage_type','difficulty','difficulty_label','deploy_limit','initial_cost','cost_limit','life_points','enemy_count','enemy_count_note','map_size','min_time','desc','intel','special_terrain','terrain_tag','quickcheck_enemy_base','quickcheck_enemy_with_extra18','quickcheck_diaochang','image_path','image_url','prts_url')},
     'enemy_rows': len(s['enemies']), 'device_count': len(s['devices']), 'emergency_count': len(s['emergency'])}
    for s in stages
], ['title','code','name','id','category','floor','floor_name','dlc_label','bullseye','stage_type','difficulty','difficulty_label','deploy_limit','initial_cost','cost_limit','life_points','enemy_count','enemy_count_note','map_size','min_time','desc','intel','special_terrain','terrain_tag','quickcheck_enemy_base','quickcheck_enemy_with_extra18','quickcheck_diaochang','enemy_rows','device_count','emergency_count','image_path','image_url','prts_url'])
write_csv('stage_enemies.csv', [
    {'stage': s['title'], 'stage_id': s['id'], 'section': e['section'], 'enemy': e['name'], 'display_name': e['display_name'],
     'count': e['count'], 'min_count': e['min_count'], 'level': e['level'], 'attrs': e['attrs']}
    for s in stages for e in s['enemies']
], ['stage','stage_id','section','enemy','display_name','count','min_count','level','attrs'])
write_csv('stage_devices.csv', [
    {'stage': s['title'], 'stage_id': s['id'], 'name': d['name'], 'level': d['level'], 'skill': d['skill'],
     'skill_sp': d['skill_sp'], 'range_title': d['range_title'], 'note': d['note']}
    for s in stages for d in s['devices']
], ['stage','stage_id','name','level','skill','skill_sp','range_title','note'])
write_csv('endings.csv', [{k: v for k, v in e.items() if k not in ('unlock_steps','story_parts','boss_names','boss_stages','boss_variants','key_collectibles')} for e in endings],
          ['id','name','pinyin','route_teaser','boss','condition','condition_raw','changed_text','quote','screenshot','replay_code','prts_url','prts_story_url'])
write_csv('ending_steps.csv', [{'ending_id': e['id'], 'ending_name': e['name'], 'step_index': i+1, 'depth': st['depth'], 'text': st['text']} for e in endings for i, st in enumerate(e['unlock_steps'])], ['ending_id','ending_name','step_index','depth','text'])
write_csv('ending_story_parts.csv', [{'ending_id': e['id'], 'ending_name': e['name'], **p} for e in endings for p in e['story_parts']], ['ending_id','ending_name','part','unlock_condition','title','text'])
write_csv('presences.csv', [{**{k: p[k] for k in ('name','iconId','motto','awakened_effect','awakened_quote','awakened_name')}, 'levels': p['levels'], 'notes': p['notes'], 'image_path': p['image_path'], 'prts_url': p['prts_url']} for p in presences], ['name','iconId','motto','levels','awakened_effect','awakened_quote','awakened_name','notes','image_path','prts_url'])
write_csv('squads.csv', squads, ['id','name','effect','tongbao','unlock','icon'])
write_csv('regions.csv', regions, ['name','level_id','type','quote','metrics','node_range','node_count','node_length','max_branches','layout','mechanics','prts_url'])
write_csv('deep_exploration.csv', [{**{k: e[k] for k in ('id','title','category','unlock','quote','goal','initial_recruit','initial_collectibles','available_squads','special_environment')}, 'initial_stats': e['initial_stats'], 'initial_coins': e['initial_coins'], 'rewards': e['rewards'], 'prts_url': e['prts_url']} for e in deep['entries']], ['id','title','category','unlock','quote','goal','initial_stats','initial_coins','initial_recruit','initial_collectibles','available_squads','special_environment','rewards','prts_url'])
write_csv('visitors.csv', [{**{k: v[k] for k in ('month','operator','quote','initial_stats','squad_restriction','squad_list','initial_recruit_tickets','tasks','rewards','prts_url')}, 'initial_collectibles': v['initial_collectibles'], 'transcript_parts': len(v['transcript'])} for v in visitors['visitors']], ['month','operator','quote','initial_stats','initial_collectibles','squad_restriction','squad_list','initial_recruit_tickets','tasks','rewards','transcript_parts','prts_url'])
write_csv('nodes.csv', [{'area': area, 'name': n['name'], 'chn_label': n['chn_label'], 'count_label': n['count_label'], 'lines': '\n'.join(n['lines'])} for area, arr in nodes.items() for n in arr], ['area','name','chn_label','count_label','lines'])
write_csv('quickcheck.csv', [{'stage': s['title'], 'name': s['name'], 'enemy_count_base': s['quickcheck_enemy_base'], 'enemy_count_with_extra18': s['quickcheck_enemy_with_extra18'], 'diaochang': s['quickcheck_diaochang']} for s in stages], ['stage','name','enemy_count_base','enemy_count_with_extra18','diaochang'])

print('JSON/CSV built', meta['counts'])

# ---------------- docs ----------------
# 01 overview / mechanics
main_text = (ROOT/'raw/pages/岁的界园志异.wiki').read_text(encoding='utf-8')
mech_raw = extract_section(main_text, '本主题下的独特机制与机制调整')
# drop CSS/widget/vardefine templates for readable docs
_out = []; _pos = 0
for _s, _e, _c in find_templates(mech_raw):
    if _c.startswith(('#widget:style', '#vardefine', '#widget')):
        _out.append(mech_raw[_pos:_s]); _pos = _e
_out.append(mech_raw[_pos:])
mech_raw = ''.join(_out).replace('<tabber>', '').replace('</tabber>', '')
mech_text = clean_wiki(mech_raw, keep_popup=True)
mech_text = re.sub(r'^(?:钱盒预览|装钱顺序)=$', '', mech_text, flags=re.M)
mech_text = re.sub(r'^\|-?\|\s*$', '', mech_text, flags=re.M)
mech_text = re.sub(r'^(?:壹|贰|叁|肆|伍|陆|柒)\s*$', '', mech_text, flags=re.M)
mech_text = re.sub(r'\n{3,}', '\n\n', mech_text).strip()
overview = f'''# IS6「岁的界园志异」总览与机制

**英文名**：Sui's Garden of Grotesqueries（主题曲副标题：SUI'S GARDEN OF GROTESQUERIES）  
**简称**：IS6 / IS#6；游戏内资源前缀 `rogue_5`  
**CN 上线**：2025-07-15 16:00:00；**CN 结束**：2026-03-10 16:00:00  
**内容拓展**：Ⅰ「无中生有」2025-10-16；Ⅱ「落子无悔」2026-01-24；最终更新「深入探索」2026-03-10  
**解锁条件**：通关主线关卡 3-8  
**数据快照**：2026-12-26（PRTS Wiki 中文）

## 数据规模
- 事件：{len(all_events)} 个（主线事件页 {len(events)} 个 + 代理人专属 {len(agent_events)} 个），场景 {meta["counts"]["event_scenes"]} 个，选项 {meta["counts"]["event_options"]} 个
- 收藏品（珍玩集册）：{len(collectibles)} 件
- 通宝（藏钱木盒）：{len(coins)} 枚；品相 {len(coins_data["coin_quality"]["qualities"])} 种；币制 3 种（花钱/衡钱/厉钱）
- 关卡：{len(stages)} 个（一般/紧急 {stage_categories.get("一般作战/紧急作战",0)}、祸乱 {stage_categories.get("祸乱",0)}、险路恶敌 {stage_categories.get("险路恶敌",0)}、明烛试炼 {stage_categories.get("明烛试炼",0)}、狭路相逢 {stage_categories.get("狭路相逢",0)}、鸭爵与雇员 {stage_categories.get("鸭爵与雇员",0)}、特殊挑战 {stage_categories.get("特殊挑战",0)}、坎诺特的挑战 {stage_categories.get("坎诺特的挑战",0)}）
- 结局：{len(endings)} 个；岁时：{len(presences)} 种；分队：{len(squads)} 个；区域：{len(regions)} 个；深入探索：{deep["count"]} 条；游览者：{visitors["count"]} 位
- 关卡敌人条目 {meta["counts"]["stage_enemy_rows"]} 条，独立敌人名称 {meta["counts"]["unique_enemies"]} 个；关卡装置 {meta["counts"]["stage_devices"]} 条

## 核心循环与资源
1. **探索界园**：在第 1–5 层（洪陆楼、山水阁、云瓦亭、汝吾门、见字祠）推进；通过第 5 层后根据结局条件进入第 6 层「始末陵」或隐藏区域「明灭顶」「来去处」。
2. **烛火与岁兽残识**：进入「误入奇境」等入口可进入岁兽残识（是非境/今昔境）。每走一步消耗 1 烛火，烛火耗尽返回界园；除「祸乱」战斗外还会遇到传说、杂疑、故肆、筹谋、易与、常乐、抉择、拾遗等节点。只有**伺烛客**可以参与岁兽残识中的战斗。
3. **伺烛客与燃烛**：在「指点迷津」通过留存招募券特殊招募、明烛试炼或司岁台库存令干员成为伺烛客；「先行一步」可派干员离队并在下一层带回资源（可消耗 1 生命为其燃烛）；狭路相逢胜利后也可燃烛。
4. **目标生命与护盾**：目标生命上限受限；护盾会优先抵消扣血。
5. **希望、源石锭、票券**：票券用于侧向通路（3 票券）、重投通宝、刷新诡意行商/易与商品等。
6. **通宝与钱盒**：每层/往返岁兽残识时投出 3 枚通宝，效果持续本层；可花票券重投（每层首次免费），后续可解锁“留钱”。通宝有花钱/衡钱/厉钱三种币制、普通/稀有/绝世三种稀有度，以及 10 种品相。
7. **岁时**：在界园进入特定层级时触发，效果永久持续并带入岁兽残识；高难度增强；满足条件可“醒觉”转为有利效果。
8. **化境与葫芦**：金色化境地块影响部分通宝/收藏品；作战中可能出现宝葫芦（+2 源石锭）、铁葫芦（+5，反弹伤害）、怪葫芦（+10 或偷走 10 源石锭）。
9. **雕伥**：兽首景观装置，定期吐出额外敌人并强化周围敌人；可花部署费用令其沉默 2.5 分钟；击毁掉落 4 源石锭。
10. **小八界**：彩蛋敌人，不影响关卡完成。

## 本主题独特机制（PRTS 原文整理）
{mech_text}

## 区域
| 层级/ID | 区域 | 类型 | 节点范围/长度 | 最大分支 | 节点排布 / 说明 |
|---|---|---|---|---|---|
'''
for r in regions:
    overview += f'| {r["level_id"]} | {r["name"]} | {r["type"]} | {esc(r["node_range"] or (r["node_length"] + " 节点长度"))} | {r["max_branches"] or "—"} | {esc(r["layout"] or r["quote"])} |\n'
overview += '''
## 事件节点类型（资料整理自 main 页面「事件节点」）
'''
for area, arr in nodes.items():
    overview += f'\n### {area}\n'
    for n in arr:
        label = f'{n["name"]}' + (f'（{n["count_label"]}）' if n.get('count_label') else '')
        overview += f'- **{label}**' + (f'（标签：{n["chn_label"]}）' if n['chn_label'] and n['chn_label'] != n['name'] else '') + '：' + '；'.join(n['lines'][:2]) + '\n'

overview += f'''
## 初始探索状态（常规行动）
- 目标生命值 8，希望 6，源石锭 6，可携带干员 6，招募券留存上限 4，票券 0，钱盒容量 7（PRTS 常规行动初始表；分队/收藏品/古今学识可修正）。
- 详情见 `docs/03_systems.md` 的分队、岁时、通宝、古今学识部分及原始页面 `raw/pages/岁的界园志异.wiki`。

## 主题更新记录
| 日期 | 更新 | 摘要 |
|---|---|---|
| 2025-07-15 | 正式上线 | 87 个主题关卡、3 个结局、233 个收藏品、初始分队/事件/岁时体系 |
| 2025-10-16 | 内容拓展·Ⅰ：无中生有 | 追加 27 个关卡、结局 4「无中生有」、3 个分队、28 个收藏品、10 个通宝、2 种品相 |
| 2026-01-24 | 内容拓展·Ⅱ：落子无悔 | 追加 3 个难度、结局 5「落子无悔」、3 个分队、33 个收藏品、30 个通宝、5 种品相、岁时醒觉/留钱 |
| 2026-03-10 | 最终更新：深入探索 | 新增游戏模式「深入探索」；主题完结 |

> 注：以上为 PRTS「主题更新记录」整理；部分“追加关卡/收藏品”数字在 PRTS 原文中带问号或为约数，结构化计数以 `meta.json` 与数据文件为准。
'''
(DOCS/'01_overview_mechanics.md').write_text(overview, encoding='utf-8')

# 02 endings
end_md = '# IS6 结局攻略与剧情\n\n'
for e in endings:
    end_md += f'## 结局 {e["id"]}：{e["name"]}（{e["pinyin"]}）\n\n'
    end_md += f'- **Boss/关卡**：{e["boss"]}' + (f'（{", ".join(e["boss_names"])}）' if e['boss_names'] else '') + '\n'
    if e.get('boss_variants'):
        end_md += f'- **可选变体**：{", ".join(e["boss_variants"])}\n'
    end_md += f'- **成事法（主页面条件）**：{e["condition"]}\n'
    end_md += f'- **关键收藏品**：{", ".join("【"+x+"】" for x in e["key_collectibles"]) or "无固定关键收藏品（注意排除项）"}\n'
    end_md += f'- **结局差分提示**：{e["changed_text"]}\n'
    end_md += f'- **结局引言**：{e["quote"]}\n'
    end_md += f'- **回放记录**：`{e["replay_code"]}`；结局 CG：`{e["screenshot"]}`\n\n'
    end_md += '### 进入方式\n'
    for st in e['unlock_steps']:
        indent = '  ' * st['depth']
        end_md += f'{indent}- {st["text"]}\n'
    end_md += '\n### 见字图册·界园秘辛（Story Parts）\n'
    for p in e['story_parts']:
        end_md += f'\n#### PART {p["part"]}：{p["title"]}\n\n*解锁条件：{p["unlock_condition"]}*\n\n{p["text"]}\n'
    end_md += '\n---\n\n'
(DOCS/'02_endings.md').write_text(end_md, encoding='utf-8')

# 03 events
ev_md = '# IS6 事件一览（全部选项与结果）\n\n'
ev_md += f'共 {len(all_events)} 个事件（主线 {len(events)} + 代理人 {len(agent_events)}），{meta["counts"]["event_scenes"]} 个场景，{meta["counts"]["event_options"]} 个选项。\n\n'
ev_md += '约定：`→ 场景N` 指向同一事件内第 N 个场景（1-based）；`subChoices` 表示该选项下的子分歧。类型为 PRTS `etype`。\n\n'
for e in all_events:
    ev_md += f'## {e["title"]}（{e["type"]}）\n\n'
    ev_md += f'- key：`{e["key"]}`；楼层：{e["floors"] or "未标注"}；场景 {e["scene_count"]}；选项 {e["option_count"]}\n'
    ev_md += f'- 来源：{e["prts_url"]}\n\n'
    if e['notes']:
        ev_md += '\n'.join('> ' + n.replace('\n', ' ') for n in e['notes']) + '\n\n'
    for s in e['scenes']:
        label = s['title'] or s['id'] or f'场景{s["index"]+1}'
        tag = '起始' if s['index'] == 0 else f'场景{s["index"]+1}'
        ev_md += f'### 场景 {s["index"]+1}：{label}'
        if s['ename'] and s['ename'] != s['title']: ev_md += f' / {s["ename"]}'
        ev_md += f'（{tag}）\n\n'
        if s['description']:
            ev_md += s['description'] + '\n\n'
        if s['edesc']:
            ev_md += '> ' + s['edesc'].replace('\n', ' ') + '\n\n'
        if s['options']:
            ev_md += '| # | 类型 | 选项 | 结果 / 条件 | 额外说明 | 跳转 | 子分歧 |\n|---|---|---|---|---|---|---|\n'
            for i, o in enumerate(s['options']):
                dest = (f'场景{o["dest"]+1}（{o.get("dest_scene","")}）' if o['dest'] is not None else '—')
                subs = '；'.join(f'{x["label"]}→场景{x["dest"]+1}' if x['dest'] is not None else x['label'] for x in o['sub_choices'])
                extra_bits = []
                if o['collection_id']: extra_bits.append('收藏品ID:' + o['collection_id'])
                if o['item_name']: extra_bits.append('道具:' + o['item_name'])
                ev_md += f'| {i+1} | {o["type"]} | {esc(o["label"])} | {esc(o["result"])} | {esc(o["extra"] + ("；" + "；".join(extra_bits) if extra_bits else ""))} | {esc(dest)} | {esc(subs)} |\n'
            ev_md += '\n'
        else:
            ev_md += '*（无选项）*\n\n'
    ev_md += '---\n\n'
(DOCS/'03_events.md').write_text(ev_md, encoding='utf-8')

# 04 collectibles
col_md = '# IS6 收藏品（珍玩集册）\n\n'
col_md += f'共 {len(collectibles)} 件。稀有度：低稀有度（0）{sum(1 for c in collectibles if c["rarity"]=="0")}、中稀有度（1）{sum(1 for c in collectibles if c["rarity"]=="1")}、高稀有度（2）{sum(1 for c in collectibles if c["rarity"]=="2")}。\n\n'
for cat in ['多元奇物','生存助力','斗争之物','专业工具','巧用收藏','支援道具','叙事珍奇','泰拉之密','尘封遗物']:
    items = [c for c in collectibles if c['category'] == cat]
    if not items: continue
    col_md += f'## {cat}（{len(items)}）\n\n'
    col_md += '| ID | 名称 | 稀有度 | 售价 | 效果 | 描述 | 获取/解锁条件 | 备注/角标 |\n|---|---|---|---|---|---|---|---|\n'
    for c in items:
        price = '/'.join(x for x in [c['price'] and f"{c['price']}{c['currency'] or '源石锭'}", c['price2'] and f"{c['price2']}{c['currency2'] or '目标生命'}"] if x)
        cond = '；'.join(x for x in [c['acquisition'], c['condition']] if x)
        notes = '；'.join(x for x in [c['note'], '、'.join(b['label'].replace('\n',' ') for b in c['badges'])] if x)
        col_md += f'| {c["id"]} | {esc(c["name"])} | {c["rarity_name"]} | {price or "—"} | {esc(c["effect"])} | {esc(c["description"])} | {esc(cond) or "—"} | {esc(notes) or "—"} |\n'
    col_md += '\n'
(DOCS/'04_collectibles.md').write_text(col_md, encoding='utf-8')

# 05 stages
st_md = '# IS6 关卡一览与详情\n\n'
st_md += f'共 {len(stages)} 个关卡，{meta["counts"]["stage_enemy_rows"]} 条敌人记载、{meta["counts"]["stage_devices"]} 条装置记载。\n\n'
st_md += '## 速查表\n\n| 关卡 | 类别 | 层级 | DLC | 部署 | 敌人数量（PRTS） | 地图 | 最短用时 | 敌人条目 | 装置 |\n|---|---|---|---|---|---|---|---|---|---|\n'
for s in stages:
    st_md += f'| {esc(s["title"])} | {s["category"]} | {s["floor_name"] or "—"} | {s["dlc_label"]} | {s["deploy_limit"]} | {esc(s["enemy_count"] or "—")} | {s["map_size"]} | {s["min_time"]} | {len(s["enemies"])} | {len(s["devices"])} |\n'
st_md += '\n## 各关卡详情\n\n'
for s in stages:
    st_md += f'### {s["title"]}\n\n'
    st_md += f'- **关卡ID**：`{s["id"]}`；类别：{s["category"]}；层级：{s["floor_name"] or "—"}；DLC：{s["dlc_label"]}；加强版（无墨长卷 bullseye）：{"是" if s["bullseye"] else "否"}\n'
    st_md += f'- **部署上限** {s["deploy_limit"]}；初始COST {s["initial_cost"]}；COST上限 {s["cost_limit"]}；目标点耐久 {s["life_points"]}\n'
    st_md += f'- **敌人数量**：{s["enemy_count"] or "—"}' + (f'（{s["enemy_count_note"]}）' if s['enemy_count_note'] else '') + f'；地图 {s["map_size"]}；最短用时 {s["min_time"]}\n'
    st_md += f'- **PRTS 速查**：基础敌人 {s["quickcheck_enemy_base"] or "—"}；含18难度额外敌人 {s["quickcheck_enemy_with_extra18"] or "—"}；雕伥 {s["quickcheck_diaochang"] or "—"}\n'
    st_md += f'- **来源**：{s["prts_url"]}\n\n'
    if s['desc']:
        st_md += f'**关卡描述**：{s["desc"]}\n\n'
    if s['intel']:
        st_md += f'**普通/基础情报**：\n\n{s["intel"]}\n\n'
    if s['special_terrain']:
        st_md += f'**特殊地形效果**：{s["special_terrain"]}\n\n'
    for em in s['emergency']:
        st_md += f'**紧急/变体：{em["subtype"] or em["template"]}**（难度 {em["difficulty"]}）\n\n'
        if em['desc']: st_md += f'- 描述：{em["desc"]}\n'
        if em['intel']: st_md += f'- 情报：{em["intel"]}\n'
        st_md += '\n'
    if s['enemies']:
        st_md += '**敌方情报**\n\n| 分区 | 敌人 | 显示名 | 数量 | 下限 | 级别 | 额外属性 |\n|---|---|---|---|---|---|---|\n'
        for e in s['enemies']:
            attrs = '；'.join(f'{k}={v}' for k, v in e['attrs'].items())
            st_md += f'| {e["section"] or "—"} | {esc(e["name"])} | {esc(e["display_name"]) or "—"} | {e["count"]} | {e["min_count"] or "—"} | {e["level"]} | {esc(attrs) or "—"} |\n'
        st_md += '\n'
    if s['devices']:
        st_md += '**装置**\n\n| 名称 | 等级 | 技能 | 技能SP | 范围 | 备注 |\n|---|---|---|---|---|---|\n'
        for d in s['devices']:
            st_md += f'| {esc(d["name"])} | {d["level"]} | {esc(d["skill"])} | {esc(d["skill_sp"])} | {esc(d["range_title"])} | {esc(d["note"])} |\n'
        st_md += '\n'
    st_md += '---\n\n'
(DOCS/'05_stages.md').write_text(st_md, encoding='utf-8')

# 06 collectibles/stages done; write systems doc
sys_md = '# IS6 主题系统：通宝、岁时、分队、区域、深入探索、游览者\n\n'
sys_md += '## 通宝（藏钱木盒）\n\n'
sys_md += f'共 {len(coins)} 枚：花钱 {sum(1 for c in coins if c["coin_type"]=="花钱")}、衡钱 {sum(1 for c in coins if c["coin_type"]=="衡钱")}、厉钱 {sum(1 for c in coins if c["coin_type"]=="厉钱")}；稀有度 普通/稀有/绝世。\n\n'
sys_md += '### 币制\n\n| 币制 | 说明 | 题词 |\n|---|---|---|\n'
for t in coins_data['coin_quality']['types']:
    sys_md += f'| {t["name"]} | {t["description"]} | {t["motto"]} |\n'
sys_md += '\n### 品相\n\n| 品相 | 效果 |\n|---|---|\n'
for q in coins_data['coin_quality']['qualities']:
    sys_md += f'| {q["name"]} | {esc(q["effect"])} |\n'
sys_md += '\n### 通宝列表\n\n| ID | 名称 | 币制 | 稀有度 | 分类 | 源石锭价 | 生命价 | 效果 | 描述 | 获取/备注/角标 |\n|---|---|---|---|---|---|---|---|---|---|\n'
for c in coins:
    notes = '；'.join(x for x in [c['acquisition'], c['note'], '、'.join(b['label'].replace('\n',' ') for b in c['badges'])] if x)
    sys_md += f'| {c["id"]} | {esc(c["name"])} | {c["coin_type"]} | {c["rarity"]} | {c["category"]} | {c["price_silver"] or "—"} | {c["price_life"] or "—"} | {esc(c["effect"])} | {esc(c["description"])} | {esc(notes) or "—"} |\n'
sys_md += '\n### 筹谋与交换规则\n\n' + coins_data['mechanism']['chenmou'] + '\n\n' + coins_data['mechanism']['exchange_rules'] + '\n\n'

sys_md += '## 岁时（秉烛岁谱）\n\n| 岁时 | 题词 | 朦胧 | 真切 | 入髓 | 醒觉 | 醒觉承名 | 备注 |\n|---|---|---|---|---|---|---|---|\n'
for p in presences:
    sys_md += f'| {p["name"]} | {esc(p["motto"])} | {esc(p["levels"]["朦胧"])} | {esc(p["levels"]["真切"])} | {esc(p["levels"]["入髓"])} | {esc(p["awakened_effect"])} | {p["awakened_name"] or "—"} | {esc("；".join(p["notes"])) or "—"} |\n'
sys_md += '\n## 分队\n\n| ID | 分队 | 效果 | 分队通宝 | 解锁条件 |\n|---|---|---|---|---|\n'
for s in squads:
    sys_md += f'| {s["id"]} | {s["name"]} | {esc(s["effect"])} | {", ".join(t["name"] for t in s["tongbao"]) or "—"} | {esc(s["unlock"]) or "—"} |\n'
sys_md += '\n## 区域\n\n| 层级/ID | 区域 | 类型 | 题词 | 节点 | 排布 |\n|---|---|---|---|---|---|\n'
for r in regions:
    nodes_desc = r['node_range'] or r['node_length']
    sys_md += f'| {r["level_id"]} | {r["name"]} | {r["type"]} | {esc(r["quote"])} | {esc(nodes_desc)} | {esc(r["layout"]) or "—"} |\n'
sys_md += '\n### 区域规则原文整理\n\n'
for r in regions:
    sys_md += f'#### {r["name"]}（{r["type"]}）\n\n{r["mechanics"]}\n\n'
sys_md += '## 深入探索\n\n'
for cat in deep['categories']:
    sys_md += f'- **{cat["name"]}**：{cat["unlock"]}\n'
sys_md += '\n| ID | 条目 | 分类 | 调查目标 | 初始生命/希望/源石锭/干员 | 初始通宝 | 特殊环境 | 报酬 |\n|---|---|---|---|---|---|---|---|\n'
for e in deep['entries']:
    st = e['initial_stats']
    coins_desc = '、'.join(f"{c['name']}×{c['count']}" for c in e['initial_coins']) or '—'
    rew = '、'.join(f"{r['name']}×{r['qty']}" for r in e['rewards']) or '—'
    sys_md += f'| {e["id"]} | {e["title"]} | {e["category"]} | {esc(e["goal"])} | {st["life"]}/{st["hope"]}/{st["silver"]}/{st["operators"]} | {esc(coins_desc)} | {esc(e["special_environment"])} | {esc(rew)} |\n'
sys_md += '\n## 游览者列表\n\n'
for v in visitors['visitors']:
    sys_md += f'### {v["month"]}：{v["operator"]}\n\n'
    sys_md += f'- 题词：{v["quote"]}\n- 初始状态：' + '，'.join(f'{k}={val}' for k, val in v['initial_stats'].items()) + '\n'
    sys_md += f'- 初始收藏品：{", ".join(c["name"] for c in v["initial_collectibles"]) or "—"}\n'
    sys_md += f'- 可选分队：{", ".join(x["name"] for x in v["squad_list"]) or v["squad_restriction"]}\n'
    sys_md += f'- 初始招募券：{"; ".join("/".join(g) for g in v["initial_recruit_tickets"]) or "—"}\n'
    sys_md += f'- 委托任务：{"; ".join(v["tasks"]) or "—"}；报酬：{", ".join(r["name"]+"×"+r["qty"] for r in v["rewards"]) or "—"}\n'
    sys_md += f'- 访谈篇章：{"; ".join(p["title"] + "（" + p["unlock_condition"] + "）" for p in v["transcript"])}\n\n'
    for p in v['transcript']:
        sys_md += f'#### 访谈 PART {p["part"]}：{p["title"]}\n\n{p["text"]}\n\n'
sys_md += '## 古今学识\n\n'
sys_md += knowledge['overview'] + '\n\n'
for st in knowledge['stages']:
    sys_md += f'### {st["name"]}\n\n相关书篇：{", ".join("《"+b+"》" for b in st["books"]) or "—"}\n\n{st["text"]}\n\n'
(DOCS/'06_systems.md').write_text(sys_md, encoding='utf-8')

# 07 quick reference
qr = '# IS6 快速参考\n\n'
qr += '## 结局速查\n\n| 结局 | Boss | 关键条件 | 关键收藏品 |\n|---|---|---|---|\n'
for e in endings:
    qr += f'| {e["id"]}. {e["name"]} | {e["boss"]} | {esc(e["condition"])} | {", ".join(e["key_collectibles"]) or "—"} |\n'
qr += '\n## 关卡基础敌人数量与雕伥速查\n\n| 关卡 | 类别 | 层级 | PRTS 敌人数量 | 速查基础敌人 | 含18额外敌人 | 雕伥（普通/紧急） |\n|---|---|---|---|---|---|---|\n'
for s in stages:
    qr += f'| {s["title"]} | {s["category"]} | {s["floor_name"] or "—"} | {esc(s["enemy_count"] or "—")} | {s["quickcheck_enemy_base"] or "—"} | {s["quickcheck_enemy_with_extra18"] or "—"} | {s["quickcheck_diaochang"] or "—"} |\n'
qr += '\n## 岁时速查\n\n| 岁时 | 醒觉 | 承名 | 核心不利效果（入髓） |\n|---|---|---|---|\n'
for p in presences:
    qr += f'| {p["name"]} | {esc(p["awakened_effect"])} | {p["awakened_name"] or "—"} | {esc(p["levels"]["入髓"])} |\n'
qr += '\n## 收藏品解锁/获取条件（有条件的条目）\n\n| ID | 名称 | 条件 | 获取方式 |\n|---|---|---|---|\n'
for c in collectibles:
    if c['condition'] or c['acquisition']:
        qr += f'| {c["id"]} | {esc(c["name"])} | {esc(c["condition"]) or "—"} | {esc(c["acquisition"]) or "—"} |\n'
qr += '\n## 关键 Boss 关\n\n| 关卡 | 层级 | 关联结局 |\n|---|---|---|\n'
boss_map = {'ISW-DF 破岁阵祀':'结局1 依律镇抚','ISW-DF 昔字如烟':'结局2 长卷留痕','ISW-DF 谋岁者':'结局3 黑白入玄','ISW-DF 末狩':'结局4 无中生有','ISW-DF 定乾坤':'结局5 落子无悔','ISW-DF 天数将易':'结局1/2 第5层强化版','ISW-DF 往昔难忆':'结局1/2 第5层强化版（持有墨化残碑）','ISW-DF 止变':'结局5 可选高难变体','ISW-DF 止变(役群兽)':'结局5 可选高难变体','ISW-DF 定乾坤(定本源)':'结局5 可选高难变体','ISW-DF 录忆':'结局5 前置特殊战斗'}
for s in stages:
    if s['title'] in boss_map:
        qr += f'| {s["title"]} | {s["floor_name"] or "—"} | {boss_map[s["title"]]} |\n'
(DOCS/'07_quick_reference.md').write_text(qr, encoding='utf-8')

# 08 sources / raw links
src_md = '# 来源与原始归档\n\n'
src_md += '## PRTS API\n- `https://prts.wiki/api.php`，`action=parse&prop=wikitext|text&format=json&formatversion=2`\n- 页面发现：`action=query&list=allpages&apprefix=岁的界园志异&aplimit=500`\n- 请求头包含浏览器 User-Agent、Accept、Accept-Language、Referer `https://prts.wiki/`。\n\n'
src_md += '## 已归档页面（raw/pages）\n'
for fn in sorted((ROOT/'raw/pages').glob('*.wiki')):
    src_md += f'- `{fn.relative_to(ROOT)}` ({fn.stat().st_size:,} bytes)\n'
src_md += f'\n## 已归档关卡页面（raw/stages）\n共 {len(list((ROOT/"raw/stages").glob("*.wiki")))} 个关卡 wikitext，索引见 `raw/stages_index.json`。\n\n'
src_md += '## 图片\n- 收藏品/通宝图标：`https://torappu.prts.wiki/assets/roguelike_topic_itempic/{iconId}.png`\n- 关卡地图：`https://torappu.prts.wiki/assets/map_preview/{关卡id}.png`\n- 结局 CG / 岁时图标：PRTS 文件页经 API `imageinfo` 获取缩略图 URL。\n- 下载清单见 `assets/images/manifest.json`。\n'
(DOCS/'08_sources.md').write_text(src_md, encoding='utf-8')
print('docs built')
