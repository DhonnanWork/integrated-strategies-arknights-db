#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re, json, sys
from pathlib import Path
from collections import Counter, OrderedDict
ROOT = Path('/tmp/opencode/is5-scrape')
RAW = ROOT / 'raw' / 'templates'
OUT = ROOT / 'data' / 'json'
sys.path.insert(0, str(ROOT / 'scripts'))
from parse_templates import find_templates, parse_template_content
from parse_all import clean_wiki, sv
from build_data import clean_extra

def wfile(n): return (RAW / f'{n}.wiki').read_text(encoding='utf-8')
def rj(n): return json.loads((OUT / n).read_text(encoding='utf-8'))
def dump(n, obj):
    (OUT / n).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')
    print('wrote', n)

# ---------------- eras ----------------
def build_eras():
    t = wfile('萨卡兹的无终奇语__巫仪档案库')
    sec = t.split('==年代追忆==')[1].split('==灵视旋律==')[0]
    rows = re.split(r'\n\|-', sec)
    eras = []; cur = None
    for row in rows:
        m = re.search(r'集成战略 5 年代 (\d+)\.png', row)
        if m:
            cur = {'num': int(m.group(1)), 'name': '', 'quote': '', 'duration': '',
                   'image': f'集成战略 5 年代 {m.group(1)}.png', 'effects': {}, 'notes': []}
            eras.append(cur)
            mn = re.search(r"<big>'''(.+?)'''</big>", row)
            if mn: cur['name'] = sv(mn.group(1))
            mq = re.search(r"<br>''([^']+)''", row)
            if mq: cur['quote'] = clean_extra(mq.group(1))
            md = re.search(r'生成后持续：([^<\n]+)', row)
            if md: cur['duration'] = clean_extra(md.group(1))
            continue
        if not cur: continue
        if 'colspan=2' in row:
            mm = re.search(r'colspan=2[^|]*\|(.*)', row, re.S)
            if mm: cur['notes'].append(clean_extra(mm.group(1)))
        mp = re.search(r'(成型期|扩张期|鼎盛期)', row)
        if mp:
            phase = mp.group(1)
            # effect cell lines: lines starting | excluding style/phase label line
            lines = row.splitlines()
            effs = []
            for l in lines:
                ls = l.strip()
                if not ls.startswith('|'): continue
                if 'style=' in ls and phase in ls: continue
                val = ls.lstrip('|').strip()
                if val.startswith('rowspan='):
                    val = val.split('|', 1)[1] if '|' in val else val
                if val and 'style=' not in val and 'colspan' not in val:
                    effs.append(val)
            if effs:
                cur['effects'][phase] = clean_extra(' '.join(effs))
    for e in eras:
        if e['name'] == '悖论':
            e['effects'] = {p: '战场上我方单位的形象不再可见（我方单位模型变为黑色）' for p in ('成型期', '扩张期', '鼎盛期')}
        elif e['name'] == '魔王年代':
            for p in e['effects']:
                e['effects'][p] = e['effects'][p].replace('处于年代印痕中的无法', '处于年代印痕中的我方单位无法')
    return eras

# ---------------- updates ----------------
def build_updates():
    t = wfile('萨卡兹的无终奇语')
    sec = t.split('==主题更新记录==')[1].split('==开始探索==')[0]
    # take table rows
    rows = re.split(r'\n\|-', sec)
    out = []
    for row in rows:
        if '202' not in row: continue
        # remove table header/comment lines
        cells = [clean_extra(x) for x in re.split(r'\|\|', row.replace('\n', ' ')) if x.strip()]
        # expected first cells: '| 2025/3/7' etc
        joined = ' '.join(cells)
        md = re.search(r'(\d{4}/\d{1,2}/\d{1,2})', joined)
        if not md: continue
        date = md.group(1)
        rest = joined[joined.find(date)+len(date):]
        rest = rest.lstrip('| ').strip()
        # split major and detail by last part? we lost cell structure; redo line-based
        lines = [l.strip() for l in row.splitlines() if l.strip()]
        # reconstruct cells with || split
        raw_cells = []
        cur = ''
        for l in lines:
            if l.startswith('|'):
                l = l[1:]
                parts = l.split('||')
                cur += parts[0]
                raw_cells.append(cur)
                for p in parts[1:]:
                    raw_cells.append(p)
                cur = ''
            else:
                if raw_cells: raw_cells[-1] += ' ' + l
                else: cur += ' ' + l
        rc = [clean_extra(c) for c in raw_cells]
        rc = [c for c in rc if c and c not in ('}', '|}')]
        # first cell contains date; second major; third details
        major = rc[1] if len(rc) > 1 else ''
        details = ' '.join(rc[2:]) if len(rc) > 2 else ''
        details = details.rstrip(' }').strip()
        # clean '——'
        out.append({'date': date, 'major': major, 'details': details, 'raw_cells': rc})
    # dedupe preserving order
    seen = set(); res = []
    for u in out:
        if u['date'] in seen: continue
        seen.add(u['date']); res.append(u)
    return res

# ---------------- endings ----------------
ENDING_DEFS = [
    dict(id=1, order='Ending 01', key='RO4-END-1', title_cn='憧憬未来', title_en='THE END?',
         subtitle='从熔炉里出去', tab_title='不好，老爷爷来了！', archive_heading='Ending 01：憧憬未来',
         collapse_class='end1', image_file='Avg pic rogue 4 34.png', image_asset='ending_01.jpg',
         boss_stage_titles=['ISW-DF 紧急授课', 'ISW-DF 思维矫正'],
         bosses=['弗莱蒙特，诸思之解答'], boss_notes=['普通形态：ISW-DF 紧急授课（ro4_b_4）', '滚动先祖强化版：ISW-DF 思维矫正（ro4_b_4_b）', '“放逐的黑棺”为伴随装置/敌人（数量0的召唤物条目）'],
         condition='在任意难度且未持有【时与光】、【阿纳萨羯磨】或【无终之钥】的情况下，完成关卡 ISW-DF 紧急授课 或 ISW-DF 思维矫正。',
         summary='尚未完结的故事被巫妖之主粗暴地打断，比起安抚亡魂，他更希望你们将砖石垒在当下。',
         quote='你大胆的假设与想象最终促成了这个结局。'),
    dict(id=2, order='Ending 02', key='RO4-END-2', title_cn='双王记', title_en='TWIN CROWNS',
         subtitle='如此故事圆满', tab_title='如果是两位魔王呢？', archive_heading='Ending 02：双王记',
         collapse_class='end2', image_file='Avg pic rogue 4 35.png', image_asset='ending_02.jpg',
         boss_stage_titles=['ISW-DF 朝谒', 'ISW-DF 魂灵朝谒'],
         bosses=['特雷西斯，黑冠尊主', '特蕾西娅，黑冠圣贤（装置/伴随领袖）'],
         boss_notes=['普通形态：ISW-DF 朝谒（ro4_b_5）', '滚动先祖强化版：ISW-DF 魂灵朝谒（ro4_b_5_b）', '关卡装置包含“尊主的残影”“特蕾西娅，黑冠圣贤”'],
         condition='在任意难度且未持有【时与光】、【阿纳萨羯磨】或【无终之钥】的情况下，完成关卡 ISW-DF 朝谒 或 ISW-DF 魂灵朝谒。',
         summary='双王带来大地的和解，生灵共享友爱与哺育。这是人的时代，是两个世纪终于疗愈的伤痕，是萨卡兹乐于分享的梦想家园。',
         quote='你大胆的假设与想象最终促成了这个结局。它震颤着你的灵魂，让你恍惚了许久都没能缓过神来。'),
    dict(id=3, order='Ending 03', key='RO4-END-3', title_cn='天使之城', title_en='CITY OF ANGELS',
         subtitle='假说现在成立', tab_title='这真的可能吗？', archive_heading='Ending 03：天使之城',
         collapse_class='end3', image_file='Avg pic rogue 4 36.png', image_asset='ending_03.jpg',
         boss_stage_titles=['ISW-DF 圣城'],
         bosses=['博卓卡斯替，圣卫铳骑'],
         boss_notes=['关卡：ISW-DF 圣城（ro4_b_6）', '关卡装置含“圣卫坚盾”', '第13难度及以上圣卫坚盾由1级替换为30级'],
         condition='在任意难度且未持有【无终之钥】的情况下完成关卡 ISW-DF 圣城。',
         summary='一声铳响，“萨科塔”与“萨卡兹”这两个名词一并失佚，只余一个光明而神圣的词语流传于世：提卡兹。',
         quote='萨卡兹就是萨科塔，这怪异的故事深深吸引了你，以至于死魂灵的愤怒和巫妖之主的介入都无法将你从中拖离......'),
    dict(id=4, order='Ending 04', key='RO4-END-4', title_cn='遁入阇那', title_en='WISDOM OF KAŚJÑĀNA',
         subtitle='一莲生浮若梦', tab_title='传说是真实的吗？', archive_heading='Ending 04：遁入阇那',
         collapse_class='end4', image_file='Avg pic rogue 4 39.png', image_asset='ending_04.jpg',
         boss_stage_titles=['ISW-DF 授法'],
         bosses=['奎隆，摩诃萨埵权化'],
         boss_notes=['关卡：ISW-DF 授法（ro4_b_7）', '关卡装置含“尼卢火”；进入“无忧觉”阶段后触发决战场地'],
         condition='在任意难度且未持有【无终之钥】的情况下完成关卡 ISW-DF 授法。',
         summary='结晶抑或闪烁，水面也许无波。缘起，法成。迦师坻耶之门，就此洞开。',
         quote='奎隆与你们分享了许多故事和寓言。今日，你们互相启示，明天，你们就将结伴进入阿纳萨的家园、如法的国土——迦师坻耶。'),
    dict(id=5, order='Ending 05', key='RO4-END-5', title_cn='无瑕之日', title_en='IMPECCABLE DAY',
         subtitle='故事终有尽时', tab_title='“魔王”，降临在此处。', archive_heading='Ending 05：无瑕之日',
         collapse_class='end5', image_file='Avg pic rogue 4 47.png', image_asset='ending_05.jpg',
         boss_stage_titles=['ISW-DF 不容拒绝'],
         bosses=['“阿米娅”，炉芯终曲', '博卓卡斯替，圣卫铳骑（第一形态）', '特雷西斯，黑冠尊主（第一形态）', '凯尔希(敌方)&菈玛莲&歌利亚'],
         boss_notes=['关卡：ISW-DF 不容拒绝（ro4_b_8）', '若持有【终结的实相】，额外出现：奎隆，摩诃萨埵权化（仅第二形态）&托生莲座；曼弗雷德（仅第一形态）&帝国前锋百战精锐&乌萨斯平民，并激活伦蒂尼姆城防副炮'],
         condition='在任意难度完成关卡 ISW-DF 不容拒绝。',
         summary='无论是已竟的，还是未竟的，诸般故事的苦难都将在这一日结束。',
         quote='“魔王毁灭了一切。”——死魂灵们如此想象着。可如果时间足够久远，如果“阿米娅”真能寻到那拯救一切的答案，那么，每个陷入静滞中的生灵都将得到救赎。'),
]

def build_endings():
    regions = rj('regions.json')['regions']
    steps_by_class = {}
    for reg in regions:
        for eu in reg.get('ending_unlock', []):
            steps_by_class[eu['ending_class']] = eu['steps']
    arch = wfile('萨卡兹的无终奇语__巫仪档案库')
    sec = arch.split('==预言诗篇==')[1].split('==PRTS额外资料==')[0]
    aprts = re.split(r'=== ?(Ending 0\d：[^=]+?) ?===', sec)
    story = {}
    for i in range(1, len(aprts), 2):
        h = aprts[i].strip(); body = aprts[i+1]
        parts = []
        # split by PART header chunks
        chunks = re.split(r"(?='''PART \d+''')", body)
        for ch in chunks:
            mp = re.match(r"'''PART (\d+)'''\s*<small>(.*?)</small>", ch, re.S)
            if not mp: continue
            mt = re.search(r'<span style="font-size: x-large;">(.*?)</span>', ch)
            parts.append({
                'part': int(mp.group(1)),
                'requirement': clean_extra(re.sub(r'<[^>]+>', '', mp.group(2))).replace('{{模糊|', '').replace('}}', ''),
                'title': clean_extra(re.sub(r'<[^>]+>', '', mt.group(1))) if mt else '',
            })
        story[h] = parts
    endings = []
    for d in ENDING_DEFS:
        e = dict(d)
        e['unlock_steps'] = steps_by_class.get(d['collapse_class'], [])
        e['story_parts'] = story.get(d['archive_heading'], [])
        # boss enemy counts from stages
        badges = []
        for t in d['boss_stage_titles']:
            badges.append(t)
        e['source'] = 'PRTS Wiki: 萨卡兹的无终奇语 #结局 + #区域 + 萨卡兹的无终奇语/巫仪档案库 #预言诗篇'
        endings.append(e)
    # hidden/extra ending (death in hidden floor)
    hidden = {
        'id': 'extra_death', 'order': '隐藏结局/失败分支', 'key': '(ISW-DF ???)',
        'title_cn': '无迹可寻', 'title_en': 'No Trace Left', 'subtitle': '　', 'tab_title': '　',
        'archive_heading': '', 'collapse_class': 'end_death', 'image_file': '', 'image_asset': '',
        'boss_stage_titles': ['(ISW-DF_%3F%3F%3F)'],
        'bosses': ['“阿米娅”，炉芯终曲'],
        'boss_notes': ['隐藏层“无终安息（诡谲断章形态）”的终点；关卡页面在 PRTS 不存在（链接为无效标题 (ISW-DF_%3F%3F%3F)）。', '事件链：不期而遇「消失——」→「消失……」→「消失。」→ 命运所指（　）→ 险路恶敌（　）。', '该战斗中仅有“阿米娅”，炉芯终曲一名敌人，且无法阻止其进入目标点。'],
        'condition': '在无终安息隐藏层（诡谲断章形态）中走完「消失——」事件链并进入无名险路恶敌；无法阻止“阿米娅”，炉芯终曲进入目标点。',
        'summary': '炉熄之声后，讲述者缄默不言。',
        'quote': '',
        'unlock_steps': [
            '以诡谲断章形式进入第Ω层「无终安息」：在该层内若无生效中的年代，则触发年代：魔王年代。',
            '节点排布：【不期而遇（消失——）】→【不期而遇（消失……）】→【不期而遇（消失。）】→【命运所指（　）】→ 险路恶敌（ISW-DF ???，仅有“阿米娅”，炉芯终曲）。',
            '该区域的不期而遇节点均无法刷新，经过后变为模糊状态。',
        ],
        'story_parts': [],
        'source': 'PRTS Wiki: 萨卡兹的无终奇语 #区域（无终安息 诡谲断章）',
    }
    endings.append(hidden)
    return endings

# ---------------- meta & systems ----------------
def build_meta():
    events = rj('events.json'); cols = rj('collectibles.json'); th = rj('thoughts.json')
    stages = rj('stages.json'); squads = rj('squads.json'); diffs = rj('difficulties.json')
    regs = rj('regions.json')['regions']; narrs = rj('narrators.json')
    deep = rj('deep_exploration.json'); endings = rj('endings.json')
    nodes = rj('nodes.json'); craft = rj('crafting.json'); eras = build_eras()
    updates = build_updates()
    meta = OrderedDict()
    meta['theme_id'] = 'IS5'
    meta['internal_code'] = 'rogue_4 / RO4'
    meta['name_cn'] = '萨卡兹的无终奇语'
    meta['name_en'] = "Sarkaz's Furnaceside Fables"
    meta['subtitle_en'] = "SARKAZ'S FURNACE SIDE FABLES"
    meta['full_name_cn'] = '集成战略「萨卡兹的无终奇语」'
    meta['release_cn'] = '2024-07-16 16:00:00'
    meta['final_update_cn'] = '2025-03-07'
    meta['status'] = '已完结（CN）'
    meta['unlock_condition'] = '通关主线关卡 3-8'
    meta['official_url'] = 'https://ak.hypergryph.com/is/furnacesidefables'
    meta['pv_url'] = 'https://www.bilibili.com/video/BV1hS421R74X'
    meta['prts_url'] = 'https://prts.wiki/w/萨卡兹的无终奇语'
    meta['tagline'] = ['死魂灵的声音将你引离现实。', '一场仪式，一场沟通。', '超脱大地的畅想即将开始。']
    meta['content_expansions'] = [
        {'name': '内容拓展Ⅰ', 'subtitle': '遁入阇那', 'date': '2024-10-23',
         'summary': '追加11个主题关卡（普通7、狭路相逢1、险路恶敌3，2个险路恶敌获得增强版本）；追加1个结局；新增3个分队、3个不期而遇事件、5个收藏品、12个思绪、2个去伪存真固定配方。'},
        {'name': '内容拓展Ⅱ', 'subtitle': '无瑕之日', 'date': '2025-01-09',
         'summary': '追加7个主题关卡（普通5、险路恶敌2）；追加1个结局；3个游戏难度；新增1个分队、5个分队追加效果强化、31个收藏品、3个思绪、2个去伪存真固定配方、15个历史重构节点、7个不期而遇事件；限时开放预设参数功能。'},
        {'name': '内容拓展Ⅲ', 'subtitle': '深入探索', 'date': '2025-03-07',
         'summary': '新增游戏模式：深入探索。'},
    ]
    meta['updates'] = updates
    meta['counts'] = {
        'events': len(events),
        'event_options': sum(e['option_count'] for e in events),
        'event_scenes': sum(e['scene_count'] for e in events),
        'event_types': dict(Counter(e['type'] for e in events)),
        'collectibles': len(cols),
        'collectibles_by_category': dict(Counter(c['category'] for c in cols)),
        'collectibles_by_rarity': {str(k): v for k, v in sorted(Counter(c['rarity'] for c in cols).items())},
        'thoughts': len(th),
        'thoughts_by_category': dict(Counter(t['category'] for t in th)),
        'stages': len(stages),
        'stages_with_wikitext': sum(1 for s in stages if not s.get('missing_source_page')),
        'stages_missing_source': sum(1 for s in stages if s.get('missing_source_page')),
        'stages_by_category': dict(Counter(s['category'] for s in stages)),
        'endings': len([e for e in endings if isinstance(e['id'], int)]),
        'extra_endings': len([e for e in endings if not isinstance(e['id'], int)]),
        'squads': len(squads),
        'difficulties': len(diffs),
        'regions': len([r for r in regs if r['name'] != '诡谲断章']),
        'regions_including_special': len(regs),
        'narrators': len(narrs),
        'deep_exploration_entries': len(deep),
        'eras': len(eras),
        'nodes': len(nodes),
        'crafting_recipes': len(craft),
    }
    meta['sources'] = [
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语（主题主页）', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/事件一览', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/事件一览'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/想象实体图鉴（收藏品）', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/想象实体图鉴'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/佚散思维辑录（思绪）', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/佚散思维辑录'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/巫仪档案库（结局/年代/档案）', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/巫仪档案库'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/讲述者列表', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/讲述者列表'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/深入探索', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/深入探索'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/诡意行商', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/诡意行商'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/关卡敌人数量速查', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/关卡敌人数量速查'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/年代之刺速查', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/年代之刺速查'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/思绪', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/思绪'},
        {'title': 'PRTS Wiki — 萨卡兹的无终奇语/思绪图标', 'url': 'https://prts.wiki/w/萨卡兹的无终奇语/思绪图标'},
        {'title': 'PRTS Wiki — 关卡一览/活动关卡（萨卡兹的无终奇语 section）', 'url': 'https://prts.wiki/w/关卡一览/活动关卡'},
        {'title': 'PRTS Wiki API (action=parse / query)', 'url': 'https://prts.wiki/api.php'},
    ]
    meta['snapshot_date'] = '2026-12-26'
    meta['asset_hosts'] = ['https://torappu.prts.wiki', 'https://media.prts.wiki']
    return meta, eras, endings

def build_systems(meta, eras, endings, updates):
    regs = rj('regions.json')
    systems = OrderedDict()
    systems['initial_state'] = rj('initial_state.json')
    systems['modes'] = [
        {'name': '常规行动', 'description': '标准集成战略模式；选择难度并逐级解锁（直面魂灵 → ·18）。结算获得魂灵书签与散佚迷思。'},
        {'name': '限时功能：预设模式', 'description': '主题更新期间限时开放；完成结局后可预设初始参数/开局条件（内容拓展Ⅱ新增，具体见 raw/templates/萨卡兹的无终奇语.wiki 的“限时功能：预设模式”小节）。'},
        {'name': '深入探索', 'description': '内容拓展Ⅲ（2025-03-07）新增模式；12个调查条目、4个章节，调查目标与报酬见 deep_exploration.json。'},
    ]
    systems['difficulty_system'] = {
        'name': '直面魂灵',
        'levels': 19,
        'range': '直面魂灵（0） ~ 直面魂灵·18',
        'unlock_rule': '从直面魂灵开始，通关一个难度等级即可解锁其下一级。',
        'notable_thresholds': [
            '难度3/6/9+：多元奇物收藏品由“实在的”依次强化为“巧思的/幻想的/架空的”（3~5 / 6~8 / 9~18）。',
            '难度3+/6+/9+：历史重构中的“讲述者的想象”节点（五百翻页的笔记/三千往返的构筑/一万循环的通视）自动生效。',
            '难度5/6/18：思维负担变为标准/年代进入扩张期/思维负担变为崩溃。',
        ],
        'data_file': 'difficulties.json',
        'items': rj('difficulties.json'),
    }
    systems['thought_system'] = {
        'name': '思绪与思维负荷',
        'categories': {
            '遗愿': '解读时提升收藏品产出概率；部分为结局相关关键道具。',
            '灵感': '解读时提升护盾值产出概率；也可直接使用获得临时战斗增益。',
            '构想': '解读时提升希望产出概率；亦用于拓展路线（2缕）、刷新节点（1缕）、印象重建、部分事件/狭路相逢选项。',
        },
        'attributes': ['稀有度（★1-4，去伪存真解读与奖励品质判断）', '负荷（占用思维负荷）', '售价（诡意行商出售价）'],
        'load_rules': {
            'critical_point': '思维负荷临界点：可安全承受的负荷量；可通过干员（至多3名）、收藏品、分队/历史重构提升。',
            'block_point': '阻滞点 = 向下取整(当前临界点 × 1.5)。',
            'states': [
                {'state': '清晰', 'condition': '总负荷 ≤ 临界点', 'effect': '无特殊效果。'},
                {'state': '混乱', 'condition': '临界点 < 总负荷 ≤ 阻滞点', 'effect': '每前进一步失去1点目标生命（不低于1）；5层及以后险路恶敌领袖会执行特殊战斗手段；并按思维负担追加：标准=进入战斗时所有单位部署费用+2；沉重=额外+1；崩溃=进入战斗时所有单位攻击力-20%、技力自然回复速度-20%。'},
                {'state': '阻滞', 'condition': '总负荷 > 阻滞点', 'effect': '无法进入路径意义上的下一个节点（当前节点产生的战斗不被阻止）。'},
            ],
            'operator_load_table': [
                {'rarity': '1~3★', 'elite1': '+2', 'elite2': '—'},
                {'rarity': '4★', 'elite1': '+2', 'elite2': '+4'},
                {'rarity': '5★', 'elite1': '+3', 'elite2': '+5'},
                {'rarity': '6★', 'elite1': '+4', 'elite2': '+6'},
                {'note': '5★干员“锡人”因天赋可提供更多负荷。'},
            ],
            'relief_methods': ['使用【灵感】', '舍弃任意思绪（无法找回）', '使用【构想】刷新节点', '在节点地图安排至多3名干员提升临界点'],
        },
        'other_uses': ['去伪存真解读', '印象重建', '诡意行商出售', '部分事件/狭路相逢消耗构想'],
        'data_file': 'thoughts.json',
        'counts': dict(Counter(t['category'] for t in rj('thoughts.json'))),
    }
    systems['era_system'] = {
        'name': '年代',
        'rules': [
            '与以往层级效果不同，年代会持续一定步数；没有生效中的年代时，每一步（每次离开节点时）都有概率进入年代。',
            '同时只会存在一种年代；从节点退出时年代持续步数-1，耗尽时自动离开年代。',
            '离开年代时一定不会同时进入新的年代（下1步之内不会受年代影响）。',
            '随难度等级提升，年代效果增强；年代分为成型期/扩张期/鼎盛期。',
        ],
        'data_file': 'eras.json',
        'eras': eras,
    }
    systems['impression_rebuild'] = {
        'name': '印象重建',
        'description': '本主题的特殊能力提升系统，仅常规行动生效。下一步为去伪存真/诡意行商/安全的角落时可消耗【构想】对该类节点进行“印象固化”，每次获得一个增益，最多5次，永久生效；完成5次后可消耗【构想】执行一次“印象加深”，获得仅本次探索有效的随机加深效果。',
        'cost_note': '加固消耗的构想不跨探索继承；每次探索需重新获取。',
        'nodes': rj('impression.json'),
    }
    systems['refresh_and_routing'] = {
        'refresh_rule': '几乎所有节点均可刷新：消耗1缕【构想】刷新一次，每个节点可刷新1次；刷新后节点类型必定不同于刷新前。险路恶敌/命运所指/去伪存真等不可刷新或不可刷出。',
        'vertical_paths': '开通纵向通路/刷新节点等均消耗构想；蓝图测绘分队、历史重构等可改变消耗。',
        'data_file': 'nodes.json',
        'nodes': rj('nodes.json'),
    }
    systems['crafting'] = {
        'name': '去伪存真固定配方',
        'description': '在【去伪存真】节点解读2缕思绪；除随机产物外，以下固定组合必定拼合为指定产物。',
        'recipes': rj('crafting.json'),
        'probability_note': '解读结果概率表（按遗愿/灵感/构想组合与稀有度和）详见 PRTS 主页面“事件节点”小节；随机产物可为收藏品/护盾/希望，并可能触发“杂念横生/若有所悟/灵光乍现”。',
    }
    systems['investment_system'] = {
        'name': '前瞻性投资系统（诡意行商）',
        'note': '本主题仍然有效且不与其他主题互通；投资奖赏有更新。',
        'rewards': [
            {'highest_investment': 25, 'reward': '解锁取款功能'},
            {'highest_investment': 100, 'reward': '坎诺特货柜/试探性碰碰商品事件（可触发物权纠纷/叙事要约商店战斗）'},
            {'highest_investment': 200, 'reward': '诡意行商额外出售一个商品'},
            {'highest_investment': 325, 'reward': '解锁收藏品“坎诺特印记”'},
            {'highest_investment': 500, 'reward': '诡意行商额外出售一个商品'},
        ],
        'shop_battle': {'before_floor4': 'ISW-SP 物权纠纷', 'floor4_and_after': 'ISW-SP 叙事要约'},
    }
    systems['squads'] = {'count': len(rj('squads.json')), 'data_file': 'squads.json', 'items': rj('squads.json')}
    systems['monthly'] = {
        'narrators': rj('narrators.json'),
        'note': '主题更新期间每月更新讲述者、初始条件/收藏品/分队限制/招募券/委托报酬；2025-03-01 4:00 起讲述者列表、假说辑录、本月委托栏停止每月更新，2025-03-07 主题完结。',
    }
    systems['deep_exploration'] = {'count': len(rj('deep_exploration.json')), 'data_file': 'deep_exploration.json', 'items': rj('deep_exploration.json')}
    systems['regions'] = regs
    systems['endings_overview'] = [
        {'id': e['id'], 'title_cn': e['title_cn'], 'title_en': e['title_en'], 'condition': e['condition'], 'bosses': e['bosses'], 'boss_stage_titles': e['boss_stage_titles']}
        for e in endings
    ]
    systems['updates'] = updates
    systems['hypothesis_records'] = {
        'name': '假说辑录（奖励里程碑）',
        'description': '通过获取魂灵书签提升等级获取奖励；主题完结后进度保留，可继续通过常规行动获取。等级开放购买（1至纯源石提升1级）。',
        'level_caps_timeline': [
            {'date': '2024-07-16', 'cap': 50}, {'date': '2024-08-01', 'cap': 65},
            {'date': '2024-09-01', 'cap': 80}, {'date': '2024-10-01', 'cap': 95},
            {'date': '2024-11-01', 'cap': 110}, {'date': '2024-12-01', 'cap': 125},
            {'date': '2025-01-01', 'cap': 140}, {'date': '2025-02-01', 'cap': 155},
        ],
        'score_formula': '通过层数分档(0/30/80/150/270/400/550/650) + 通过步数×1 + 普通战斗次数×10 + 招募干员次数×2 + 获得物品数×5 + 领袖战斗次数×30 + 精英战斗次数×20；求和后乘以难度倍率；再按历史重构效率转换为魂灵书签（最高1.16倍）。',
        'currency': '魂灵书签（奖励） / 散佚迷思（历史重构能力提升道具，每累计200分获得1点）',
    }
    return systems

def main():
    eras = build_eras(); dump('eras.json', eras)
    updates = build_updates(); dump('updates.json', updates)
    endings = build_endings(); dump('endings.json', endings)
    meta, _, _ = build_meta(); dump('meta.json', meta)
    systems = build_systems(meta, eras, endings, updates); dump('systems.json', systems)
    print('endings', [(e['id'], e['title_cn'], len(e['unlock_steps']), len(e['story_parts'])) for e in endings])
    print('eras', [(e['name'], e['quote'], e['duration']) for e in eras])
    print('updates', [(u['date'], u['major'][:20], u['details'][:30]) for u in updates])

if __name__ == '__main__':
    main()
