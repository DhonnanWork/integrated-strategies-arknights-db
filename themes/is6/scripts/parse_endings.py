import re, json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from wiki_utils import *
ROOT = pathlib.Path(__file__).resolve().parent.parent

STAGE_FILES = {
    'ISW-DF 破岁阵祀', 'ISW-DF 昔字如烟', 'ISW-DF 谋岁者', 'ISW-DF 末狩',
    'ISW-DF 定乾坤', 'ISW-DF 定乾坤(定本源)', 'ISW-DF 止变', 'ISW-DF 止变(役群兽)',
}

def parse_bullets(raw):
    out = []
    for line in raw.splitlines():
        l = line.strip()
        if not l.startswith('*'):
            continue
        depth = 0
        while l.startswith(':') or l.startswith('*'):
            if l.startswith(':'):
                l = l[1:]
            else:
                depth += 1; l = l[1:]
        txt = sv(l)
        if txt:
            out.append({'depth': max(0, depth - 1), 'text': txt})
    return out

def extract_region_routes(main_text):
    reg_raw = main_text[main_text.find('==区域=='):main_text.find('==事件节点==')]
    # clean full region for finding headings
    marks = []
    for m in re.finditer(r'\{\{ISArea/end\|class=end(\d)', reg_raw):
        eid = int(m.group(1))
        p = reg_raw.find("'''进入方式'''", m.end())
        if p == -1: continue
        # end at next AKCollapse/title before the next 进入方式, else end of region
        next_enter = reg_raw.find("'''进入方式'''", p + 10)
        seg_end = next_enter if next_enter != -1 else len(reg_raw)
        nt = reg_raw.find('{{AKCollapse/title|', p)
        if nt != -1 and nt < seg_end:
            seg_end = nt
        # For last ending, cut at closing div sequence if present
        raw = reg_raw[p + len("'''进入方式'''"):seg_end]
        # strip trailing closing artifacts / subsequent mechanics section
        raw = raw.split('<!---   000')[0]
        raw = re.split(r'</div>\s*(?:</div>\s*)*$', raw)[0]
        marks.append((eid, raw))
    return dict(marks)

def parse_endings():
    main = (ROOT/'raw/pages/岁的界园志异.wiki').read_text(encoding='utf-8')
    # --- main ending section ---
    end_sec = extract_section(main, '结局')
    # split into blocks by AKCollapse/title with semibig
    starts = [m.start() for m in re.finditer(r'\{\{AKCollapse/title\|', end_sec)]
    main_blocks = []
    for i, st in enumerate(starts):
        en = starts[i+1] if i+1 < len(starts) else len(end_sec)
        block = end_sec[st:en]
        nm = re.search(r'class\{\{=\}\}"semibig">([^<]+)</span>', block)
        py = re.search(r'class\{\{=\}\}"end_pinyin">([^<]+)</span>', block)
        if not nm: continue
        condm = re.search(r"'''成事法'''<br>—— · ——<br>(.*?)</div>", block, re.S)
        condition = sv(condm.group(1)) if condm else ''
        cond = condition.replace('\n', '；')
        shot = re.search(r'\[\[文件:Avg pic rogue 5 (\d+)\.png', block)
        replay = re.search(r'RO5-END-(\d+)/NBT', block)
        changed = re.search(r'<div class="end_changed"><small>.*?</small><br>(.*?)</div>', block, re.S)
        quote = re.search(r"回放记录</span>\]\]\s*<br>''(.*?)''\s*(?:\n|$)", block, re.S)
        main_blocks.append({
            'id': int(replay.group(1)) if replay else len(main_blocks)+1,
            'name': sv(nm.group(1)),
            'pinyin': py.group(1).strip() if py else '',
            'condition': cond,
            'condition_raw': condition,
            'changed_text': sv(changed.group(1)) if changed else '',
            'quote': sv(quote.group(1)) if quote else '',
            'screenshot': f'Avg_pic_rogue_5_{shot.group(1)}.png' if shot else '',
            'replay_code': f'RO5-END-{replay.group(1)}/NBT' if replay else '',
            'bosses': re.findall(r'ISW-DF [^\]|\n]+', block.split('成事法')[0] + block) if False else [],
        })
    # bosses from condition wiki links
    for mb in main_blocks:
        # re-find raw block condition again to capture links
        pass
    # redo bosses directly from condition link patterns using original end_sec blocks
    for i, st in enumerate(starts):
        en = starts[i+1] if i+1 < len(starts) else len(end_sec)
        block = end_sec[st:en]
        condm = re.search(r"'''成事法'''<br>—— · ——<br>(.*?)</div>", block, re.S)
        if i < len(main_blocks) and condm:
            main_blocks[i]['bosses'] = [sv(x) for x in re.findall(r'\[\[(ISW-DF [^|\]]+)', condm.group(1))]
    # --- region routes ---
    routes = extract_region_routes(main)
    # --- story parts from 见字图册 ---
    tuji = (ROOT/'raw/pages/岁的界园志异__见字图册.wiki').read_text(encoding='utf-8')
    mix = extract_section(tuji, '界园秘辛')
    # split by ===结局·...===
    estarts = [(m.start(), m.group(1)) for m in re.finditer(r'^===结局·([^=\n]+)===\s*$', mix, re.M)]
    stories = {}
    for i, (st, head) in enumerate(estarts):
        en = estarts[i+1][0] if i+1 < len(estarts) else len(mix)
        sec = mix[st:en]
        # name after ：
        nm = head.split('：', 1)[-1].strip()
        parts = []
        for pm in re.finditer(r"'''PART\s*(\d+)'''\s*<small>(.*?)</small>\s*\n\|\-\s*\n\|\s*<span[^>]*>(.*?)</span>.*?<poem>(.*?)</poem>", sec, re.S):
            parts.append({
                'part': int(pm.group(1)),
                'unlock_condition': sv(pm.group(2)),
                'title': sv(pm.group(3)),
                'text': sv(pm.group(4)),
            })
        stories[nm] = parts
    # --- curated boss/route metadata ---
    curated = {
        1: {'route_teaser': '愿镇抚顺遂……', 'boss_names': ['易'], 'boss_stages': ['ISW-DF 破岁阵祀'], 'key_collectibles': []},
        2: {'route_teaser': '我见这奇墨……', 'boss_names': ['“岁”'], 'boss_stages': ['ISW-DF 昔字如烟'], 'key_collectibles': ['隐蝶墨', '墨化残碑']},
        3: {'route_teaser': '我见那人！……', 'boss_names': ['“望”'], 'boss_stages': ['ISW-DF 谋岁者'], 'key_collectibles': ['忘生珍珑', '云与漆']},
        4: {'route_teaser': '大狩维天……', 'boss_names': ['后兽', '矩兽'], 'boss_stages': ['ISW-DF 末狩'], 'key_collectibles': ['无封长盒', '无墨长卷']},
        5: {'route_teaser': '击溃它。', 'boss_names': ['朔壳', '妄躯'], 'boss_stages': ['ISW-DF 定乾坤'],
            'boss_variants': ['ISW-DF 止变', 'ISW-DF 止变(役群兽)', 'ISW-DF 定乾坤(定本源)'],
            'key_collectibles': ['追忆仪', '“小磨唧”', '不息', '不赦']},
    }
    endings = []
    for mb in main_blocks:
        eid = mb['id']; cur = curated.get(eid, {})
        raw_route = routes.get(eid, '')
        steps = parse_bullets(raw_route)
        parts = stories.get(mb['name'], [])
        endings.append({
            'id': eid,
            'name': mb['name'],
            'pinyin': mb['pinyin'],
            'route_teaser': cur.get('route_teaser', ''),
            'boss': ' / '.join(cur.get('boss_stages', [])) or ' / '.join(mb['bosses']),
            'boss_names': cur.get('boss_names', []),
            'boss_stages': cur.get('boss_stages', mb['bosses']),
            'boss_variants': cur.get('boss_variants', []),
            'condition': mb['condition'],
            'condition_raw': mb['condition_raw'],
            'unlock_steps': steps,
            'key_collectibles': cur.get('key_collectibles', []),
            'changed_text': mb['changed_text'],
            'quote': mb['quote'],
            'screenshot': mb['screenshot'],
            'replay_code': mb['replay_code'],
            'story_parts': parts,
            'prts_url': 'https://prts.wiki/w/岁的界园志异#' + mb['name'],
            'prts_story_url': 'https://prts.wiki/w/岁的界园志异/见字图册#结局·' + ['壹','贰','叁','肆','伍'][eid-1] + '：' + mb['name'],
        })
    return endings

if __name__ == '__main__':
    ends = parse_endings()
    print('endings', len(ends))
    for e in ends:
        print(e['id'], e['name'], e['boss'], e['boss_names'], 'steps', len(e['unlock_steps']), 'parts', [(p['part'], p['title'], len(p['text'])) for p in e['story_parts']])
        print('  cond:', e['condition'])
        print('  first step:', e['unlock_steps'][0] if e['unlock_steps'] else None)
    print(json.dumps(ends[1], ensure_ascii=False, indent=1)[:6000])
