import re


def split_top(s, sep='|'):
    parts = []
    buf = []
    i = 0
    n = len(s)
    depth_curly = 0
    depth_sq = 0
    while i < n:
        if s.startswith('{{', i):
            depth_curly += 1
            buf.append('{{')
            i += 2
            continue
        if s.startswith('}}', i):
            depth_curly = max(0, depth_curly - 1)
            buf.append('}}')
            i += 2
            continue
        if s.startswith('[[', i):
            depth_sq += 1
            buf.append('[[')
            i += 2
            continue
        if s.startswith(']]', i):
            depth_sq = max(0, depth_sq - 1)
            buf.append(']]')
            i += 2
            continue
        c = s[i]
        if c == sep and depth_curly == 0 and depth_sq == 0:
            parts.append(''.join(buf))
            buf = []
            i += 1
            continue
        buf.append(c)
        i += 1
    parts.append(''.join(buf))
    return parts


def parse_template_content(content):
    parts = split_top(content, '|')
    pos = []
    named = {}
    order = []
    for p in parts:
        m = re.match(r'^([^=]+)=(.*)$', p, re.S)
        if m and not m.group(1).strip().startswith('[') and not m.group(1).strip().startswith('{'):
            k = m.group(1).strip()
            named[k] = m.group(2)
            order.append(k)
        else:
            pos.append(p)
    return {'name': pos[0].strip() if pos else '', 'pos': [p.strip() for p in pos[1:]], 'named': named, 'order': order, 'raw': content}


def find_templates(text):
    """Yield (start,end,content) for outermost templates."""
    i = 0
    n = len(text)
    while i < n:
        if text.startswith('{{', i):
            depth = 0
            j = i
            while j < n - 1:
                if text.startswith('{{', j):
                    depth += 1
                    j += 2
                elif text.startswith('}}', j):
                    depth -= 1
                    j += 2
                    if depth == 0:
                        yield (i, j, text[i + 2:j - 2])
                        break
                else:
                    j += 1
            i = j
        else:
            i += 1


KEEP_LAST = {'color', 'colour', 'colored', 'TextColor', '弹窗', '黑幕', '模糊', 'blur', 'Font', 'font',
             'big', 'small', 'sup', 'sub', '强调', 'serif', '高亮', '划掉', 'del', 's', '数量',
             'TextColor', '文字颜色', '颜色', '带颜色', '彩色', 'bg', 'Highlight', 'highlight'}
KEEP_FIRST = {'ruby', '注音'}
DROP = {'mdi', 'fa', '图标', 'icon', 'popup', 'popup/range', 'Cbox2', 'cbox2', 'Cbox', '黑幕/end', 'clear',
        '#widget', '#vardefine', '#set', '#invoke', '#lsth', '#lst', '#ifeq', '#var', '#switch', '编辑中',
        'UnlockMobileImg', 'AKCollapse', 'AKCollapse/title', 'templatestyles', 'pathnav2', '关卡导航'}


def _unwrap_once(s):
    out = []
    last = 0
    changed = False
    for st, en, c in find_templates(s):
        out.append(s[last:st])
        t = parse_template_content(c)
        name = t['name'].split('\n')[0].strip()
        pos = t['pos']
        named = t['named']
        repl = None
        if name in KEEP_LAST:
            if pos:
                repl = pos[-1]
            elif named:
                repl = list(named.values())[-1]
            else:
                repl = ''
        elif name in KEEP_FIRST:
            repl = pos[0] if pos else ''
        elif name in DROP:
            repl = ''
        elif name.startswith('#') or name.startswith('popup'):
            repl = ''
        elif name in ('Cbox2', 'cbox2', 'Cbox'):
            repl = named.get('text', '')
        if repl is not None:
            out.append(repl)
            last = en
            changed = True
        else:
            out.append(s[st:en])
            last = en
    out.append(s[last:])
    return ''.join(out), changed


def clean_wiki(s):
    if s is None:
        return ''
    s = str(s)
    s = s.replace('<br>', '\n').replace('<br/>', '\n').replace('<br />', '\n')
    s = re.sub(r'<ref[^>]*?/>', '', s)
    s = re.sub(r'<ref[^>]*?>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'\{\{#widget:[^{}]*(?:\{[^{}]*\}[^{}]*)*\}\}', '', s)
    # links first (outside templates too) - repeat
    for _ in range(15):
        old = s
        s = re.sub(r'\[\[(?:File|文件|Image):[^\]]*\]\]', '', s, flags=re.I)
        s = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', s)
        s = re.sub(r'\[\[([^\]]*)\]\]', r'\1', s)
        s, _ch = _unwrap_once(s)
        if s == old:
            break
    # remove remaining templates (unknown)
    for _ in range(8):
        old = s
        s = re.sub(r'\{\{[^{}]*\}\}', '', s)
        if s == old:
            break
    s = re.sub(r'\[https?://[^\s\]]+\s*([^\]]*)\]', r'\1', s)
    s = s.replace("'''", '').replace("''", '')
    s = re.sub(r'</?(?:span|div|p|sup|sub|b|i|u|small|big|center|font|ref|references|nowiki|br|hr|ruby|rt|rp|table|tr|td|th|tbody|thead|ul|ol|li|a|img|style|strong|em|code|poem|blockquote|del|s|includeonly|noinclude|onlyinclude|tabber)(?:\s[^>]*)?/?>', '', s, flags=re.I)
    s = re.sub(r'<[^<>]{1,40}>', lambda m: m.group(0), s)
    s = re.sub(r'\n{2,}', '\n', s)
    s = re.sub(r'[ \t]+', ' ', s)
    return s.strip()


def sv(v):
    return clean_wiki(v).strip()


def strip_comments(text):
    return re.sub(r'<!--.*?-->', '', text, flags=re.S)


def extract_template_field(raw, name):
    for part in split_top(raw, '|'):
        m = re.match(r'^\s*' + re.escape(name) + r'\s*=(.*)$', part, re.S)
        if m:
            return m.group(1).strip()
    return ''
