from pathlib import Path
p=Path('parse_is3.py'); s=p.read_text(encoding='utf-8')
a=s.index('def clean_wiki(s):'); b=s.index('def sv(v):')
new = r"""def _unwrap_template(content):
    parts = split_top(content, '|')
    name = parts[0].strip()
    pos = parts[1:]
    if name in ('color', 'colour', 'colored', 'TextColor', 'font', 'Font', '模糊', '黑幕', '强调', 'small', 'big', 'serif', '数量', 'bigger', 'large', '文字'):
        for p in reversed(pos):
            if p.strip():
                return p
        return ''
    if name in ('ruby', '注音', '变动数值', '术语', '修正'):
        return pos[0] if pos else ''
    if name in ('colorlink', '彩色链接'):
        return pos[-1] if pos else ''
    if name in ('mdi', 'fa', '图标', 'icon', 'popup', 'popup/range', 'popup/内容', '收藏品/角标', '收藏品/快捷图标', '道具图标', '#vardefine', '#widget', '#lsth', '#var', '#invoke', 'CSS_image_crop', '皮肤头像', '名片头像', '招聘合同', '家具', '敌人头像', 'PassageSwitch', '显示弹出'):
        return ''
    return ''

def clean_wiki(s):
    if s is None:
        return ''
    s = str(s)
    s = s.replace('<br>', '\n').replace('<br/>', '\n').replace('<br />', '\n')
    s = s.replace('{{=}}', '=').replace('{{!}}', '|')
    s = re.sub(r'\{\{(?:#)?widget:[^{}]*\}\}', '', s, flags=re.I)
    for _ in range(30):
        temps = list(find_templates(s))
        if not temps:
            break
        out = []
        last = 0
        for a, b, c in temps:
            out.append(s[last:a])
            out.append(_unwrap_template(c))
            last = b
        out.append(s[last:])
        s2 = ''.join(out)
        if s2 == s:
            break
        s = s2
    s = s.replace('{{=}}', '=').replace('{{!}}', '|')
    s = re.sub(r'\[\[(?:File|文件|Image):[^\]]*\]\]', '', s)
    s = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\[\[([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\[https?://[^\]]*\]', '', s)
    s = s.replace("'''", '').replace("''", '')
    s = re.sub(r'</?(?:span|div|p|sup|sub|b|i|u|small|big|center|font|ref|references|nowiki|br|hr|ruby|rt|rp|table|tr|td|th|tbody|thead|ul|ol|li|a|img|style|strong|em|code|poem|blockquote|tabber)(?:\s[^>]*)?/?>', '', s, flags=re.I)
    s = s.replace('{{=}}', '=').replace('{{!}}', '|')
    s = re.sub(r'\n{2,}', '\n', s)
    s = re.sub(r'[ \t]+', ' ', s)
    return s.strip()

"""
p.write_text(s[:a]+new+s[b:],encoding='utf-8')
