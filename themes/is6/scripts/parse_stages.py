import re, json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from wiki_utils import *
ROOT = pathlib.Path(__file__).resolve().parent.parent

FLOOR_NAMES = {
    '0': '今昔境/是非境（岁兽残识）', '1': '洪陆楼', '2': '山水阁', '3': '云瓦亭',
    '4': '汝吾门', '5': '见字祠', '6': '始末陵', '12': '明灭顶', '1102': '来去处',
}

def parse_stage_list_meta():
    text = (ROOT/'raw/pages/关卡一览__活动关卡.wiki').read_text(encoding='utf-8')
    sec = text.split('==岁的界园志异==')[1].split('\n==', 1)[0]
    meta = {}
    category = ''; floor = ''
    for line in sec.splitlines():
        # category header
        if '!colspan' in line:
            if '一般作战 & 紧急作战' in line: category = '一般作战/紧急作战'
            elif '祸乱' in line: category = '祸乱'
            elif '险路恶敌' in line: category = '险路恶敌'
            elif '鸭爵与雇员' in line: category = '鸭爵与雇员'
            elif '狭路相逢' in line: category = '狭路相逢'
            elif '明烛试炼' in line: category = '明烛试炼'
            elif '特殊挑战' in line: category = '特殊挑战'
            elif '坎诺特的挑战' in line: category = '坎诺特的挑战'
            if category: floor = ''
        mf = re.search(r'集成战略_6_层级_(\d+)\.png', line)
        if mf:
            floor = mf.group(1)
        # links to stages on this line
        for m in re.finditer(r'\[\[(ISW-(?:NO|DF|SP) [^|\]\n]+)', line):
            title = m.group(1).strip()
            if '&' in title: continue
            after = line[m.start():]
            # marker appears inside the link text; limit to first ~350 chars
            chunk = after[:350]
            dlc = ''
            md = re.search(r'<sup>\[([IⅠⅡⅢ]+)\]', chunk)
            if md: dlc = md.group(1)
            meta[title] = {
                'category': category,
                'floor': floor,
                'floor_name': FLOOR_NAMES.get(floor, ''),
                'dlc': dlc,
                'dlc_label': {'': '基础', 'I': '内容拓展·I（无中生有）', 'II': '内容拓展·II（落子无悔）', 'Ⅱ': '内容拓展·II（落子无悔）'}.get(dlc, dlc),
                'bullseye': 'bullseye' in chunk,
            }
    return meta

def last_heading_before(text, pos):
    hs = list(re.finditer(r'^(={2,6})\s*([^=\n]+?)\s*\1\s*$', text[:pos], re.M))
    if not hs: return ''
    return hs[-1].group(2).strip()

def parse_stage_file(path, meta):
    text = path.read_text(encoding='utf-8')
    title = path.stem.replace('__', '/')
    stage = {
        'title': title, 'code': '', 'name': '', 'id': '',
        'category': meta.get('category', ''), 'floor': meta.get('floor', ''),
        'floor_name': meta.get('floor_name', ''), 'dlc': meta.get('dlc', ''),
        'dlc_label': meta.get('dlc_label', ''), 'bullseye': meta.get('bullseye', False),
        'stage_type': '', 'difficulty': '', 'difficulty_label': '',
        'unlock': '', 'recommended_level': '', 'zone': '',
        'deploy_limit': '', 'initial_cost': '', 'cost_limit': '', 'life_points': '',
        'enemy_count': '', 'enemy_count_note': '', 'map_size': '', 'min_time': '',
        'desc': '', 'intel': '', 'special_terrain': '', 'terrain_tag': '',
        'normal': {}, 'emergency': [], 'emergency_intel': '',
        'enemies': [], 'enemy_sections': [], 'devices': [],
        'prts_url': 'https://prts.wiki/w/' + title,
    }
    popup_re = re.compile(r'\{\{popup\|([^{}]*)\}\}', re.S)
    for t in top_level_templates(text):
        name = t['name']; n = t['parsed']['named']; posn = t['start']
        heading = last_heading_before(text, posn)
        if name == '普通关卡信息':
            info = {
                'code': sv(n.get('关卡代号', '')),
                'name': sv(n.get('关卡名', '')),
                'id': sv(n.get('关卡id', '')),
                'stage_type': sv(n.get('关卡类型', '')),
                'difficulty': sv(n.get('关卡难度', '')),
                'unlock': sv(n.get('解锁条件', '')),
                'recommended_level': sv(n.get('推荐等级', '')),
                'zone': sv(n.get('所属区域', '')),
                'deploy_limit': sv(n.get('部署上限', '')),
                'initial_cost': sv(n.get('初始COST', '')),
                'cost_limit': sv(n.get('COST上限', '')),
                'life_points': sv(n.get('目标点耐久', '')),
                'enemy_count_raw': n.get('敌人数量', '').strip(),
                'enemy_count': sv(n.get('敌人数量', '')),
                'map_size': sv(n.get('地图大小', '')),
                'min_time': sv(n.get('最短用时', '')),
                'desc': sv(n.get('关卡描述', ''), keep_popup=True),
                'intel': sv(n.get('情报', ''), keep_popup=True),
                'special_terrain': sv(n.get('特殊地形效果', ''), keep_popup=True),
                'terrain_tag': sv(n.get('地形tag', '')),
                'cost': sv(n.get('作战消耗', '')),
                'drill_cost': sv(n.get('演习消耗', '')),
            }
            # popup note in enemy count
            mp = popup_re.search(info.pop('enemy_count_raw'))
            if mp:
                stage['enemy_count_note'] = sv(mp.group(1).split('|')[-1])
            stage['normal'] = info
            for k in ('code','name','id','stage_type','difficulty','unlock','recommended_level','zone',
                      'deploy_limit','initial_cost','cost_limit','life_points','enemy_count',
                      'map_size','min_time','desc','intel','special_terrain','terrain_tag'):
                stage[k] = info[k]
            stage['difficulty_label'] = {'NORMAL': '普通', 'FOUR_STAR': '紧急作战'}.get(info['difficulty'], info['difficulty'])
        elif name in ('突袭关卡信息', '险路恶敌信息', '追猎关卡信息'):
            em = {
                'template': name,
                'subtype': sv(n.get('子类型', name)),
                'code': sv(n.get('关卡代号', '')),
                'name': sv(n.get('关卡名', '')),
                'difficulty': sv(n.get('关卡难度', '')),
                'unlock': sv(n.get('解锁条件', '')),
                'zone': sv(n.get('所属区域', '')),
                'deploy_limit': sv(n.get('部署上限', '')),
                'initial_cost': sv(n.get('初始COST', '')),
                'cost_limit': sv(n.get('COST上限', '')),
                'life_points': sv(n.get('目标点耐久', '')),
                'desc': sv(n.get('关卡描述', ''), keep_popup=True),
                'intel': sv(n.get('情报', ''), keep_popup=True),
                'special_terrain': sv(n.get('特殊地形效果', ''), keep_popup=True),
            }
            stage['emergency'].append(em)
            if not stage['emergency_intel']:
                stage['emergency_intel'] = em['intel']
        elif name == '敌方情报':
            section = heading if heading not in ('敌方情报',) else ''
            nums = set()
            for k in n:
                m = re.match(r'敌人(\d+)(.*)$', k)
                if m: nums.add(int(m.group(1)))
            if section and section not in stage['enemy_sections']:
                stage['enemy_sections'].append(section)
            for i in sorted(nums):
                nm = sv(n.get(f'敌人{i}', ''))
                if not nm: continue
                raw = {k: sv(v) for k, v in n.items() if k.startswith(f'敌人{i}') and not k.startswith(f'敌人{i}0')}
                # exact prefix handling: keys like 敌人1数量 vs 敌人10...
                prefix = f'敌人{i}'
                raw = {k: sv(v) for k, v in n.items() if re.match(rf'^{prefix}(?!\d)', k)}
                extra = {k[len(prefix):]: sv(v) for k, v in n.items() if re.match(rf'^{prefix}(?!\d)', k) and k not in (prefix, prefix+'显示名', prefix+'数量', prefix+'数量下限', prefix+'级别')}
                stage['enemies'].append({
                    'name': nm,
                    'display_name': sv(n.get(f'敌人{i}显示名', '')),
                    'count': sv(n.get(f'敌人{i}数量', '')),
                    'min_count': sv(n.get(f'敌人{i}数量下限', '')),
                    'level': sv(n.get(f'敌人{i}级别', '')),
                    'section': section,
                    'attrs': extra,
                })
        elif name == '关卡装置':
            stage['devices'].append({
                'name': sv(n.get('装置名称', '')),
                'level': sv(n.get('装置等级', '')),
                'skill': sv(n.get('装置技能', '')),
                'skill_sp': sv(n.get('装置技能SP', '')),
                'range_title': sv(n.get('技能范围标题', '')),
                'note': sv(n.get('备注', ''), keep_popup=True),
            })
    return stage

def parse_all_stages():
    meta = parse_stage_list_meta()
    stages = []
    for path in sorted((ROOT/'raw/stages').glob('*.wiki')):
        title = path.stem.replace('__', '/')
        stages.append(parse_stage_file(path, meta.get(title, {})))
    # ensure all meta titles covered
    missing = [t for t in meta if t not in {s['title'] for s in stages}]
    return stages, meta, missing

if __name__ == '__main__':
    stages, meta, missing = parse_all_stages()
    print('stages', len(stages), 'meta', len(meta), 'missing meta for files', [s['title'] for s in stages if not s['category']])
    print('meta not in files', missing)
    print('categories', collections.Counter(s['category'] for s in stages))
    print('floors', collections.Counter((s['floor'], s['floor_name']) for s in stages))
    print('dlc', collections.Counter(s['dlc'] for s in stages))
    print('bullseye', [s['title'] for s in stages if s['bullseye']])
    print('enemy sections', collections.Counter(tuple(s['enemy_sections']) for s in stages))
    print('no enemies', [s['title'] for s in stages if not s['enemies']])
    print('no devices', [s['title'] for s in stages if not s['devices']])
    print('no emergency', [s['title'] for s in stages if not s['emergency']])
    print('total enemies rows', sum(len(s['enemies']) for s in stages), 'unique enemy names', len({e['name'] for s in stages for e in s['enemies']}))
    print('total devices', sum(len(s['devices']) for s in stages))
    print(json.dumps(stages[0], ensure_ascii=False, indent=1)[:3500])
