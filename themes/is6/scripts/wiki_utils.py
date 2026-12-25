import re, html

def find_templates(text):
    """Yield (start,end,content) for outermost {{...}} templates (content excludes braces)."""
    i = 0; n = len(text)
    while i < n:
        if text.startswith('{{', i):
            depth = 0; j = i
            while j < n - 1:
                if text.startswith('{{', j):
                    depth += 1; j += 2
                elif text.startswith('}}', j):
                    depth -= 1; j += 2
                    if depth == 0:
                        yield (i, j, text[i+2:j-2]); i = j; break
                else:
                    j += 1
            else:
                i = j if j > i else i + 1
        else:
            i += 1

def split_top(s, sep='|'):
    parts = []; buf = []; i = 0; n = len(s); dc = 0; ds = 0
    while i < n:
        if s.startswith('{{', i):
            dc += 1; buf.append('{{'); i += 2; continue
        if s.startswith('}}', i):
            dc = max(0, dc - 1); buf.append('}}'); i += 2; continue
        if s.startswith('[[', i):
            ds += 1; buf.append('[['); i += 2; continue
        if s.startswith(']]', i):
            ds = max(0, ds - 1); buf.append(']]'); i += 2; continue
        c = s[i]
        if c == sep and dc == 0 and ds == 0:
            parts.append(''.join(buf)); buf = []; i += 1; continue
        buf.append(c); i += 1
    parts.append(''.join(buf))
    return parts

def parse_template_content(content):
    parts = split_top(content, '|')
    pos = []; named = {}; order = []
    for p in parts:
        m = re.match(r'^([^=]+)=(.*)$', p, re.S)
        if m and not m.group(1).strip().startswith('['):
            k = m.group(1).strip(); named[k] = m.group(2); order.append(k)
        else:
            pos.append(p)
    return {'name': pos[0].strip() if pos else '', 'pos': [p.strip() for p in pos[1:]], 'named': named, 'order': order, 'raw': content}

def top_level_templates(text):
    """List dicts with name/content/start/end for top-level templates."""
    out = []
    for s, e, c in find_templates(text):
        t = parse_template_content(c)
        out.append({'start': s, 'end': e, 'content': c, 'parsed': t, 'name': t['name']})
    return out

def _strip_html(s):
    s = re.sub(r'<br\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'<hr\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'</?(?:span|div|p|sup|sub|b|i|u|small|big|center|font|ref|references|nowiki|ruby|rt|rp|table|tr|td|th|tbody|thead|ul|ol|li|a|img|style|strong|em|code|poem|blockquote|del|s|mark)(?:\s[^>]*)?/?>', '', s, flags=re.I)
    return html.unescape(s)

def clean_wiki(s, keep_popup=False):
    if s is None:
        return ''
    s = str(s)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = s.replace('<br>', '\n').replace('<br/>', '\n').replace('<br />', '\n')
    s = re.sub(r'\{\{#widget:[^{}]*\}\}', '', s)
    # collect popup content if requested
    popups = []
    if keep_popup:
        for _, _, c in find_templates(s):
            if c.startswith('popup'):
                t = parse_template_content(c)
                val = t['named'].get('内容') or (t['pos'][-1] if t['pos'] else '')
                if val: popups.append(val)
    for _ in range(12):
        old = s
        # display wrappers: last positional argument is display text
        def repl_wrapper(m):
            t = parse_template_content('x|' + m.group(1))
            if t['pos']:
                return t['pos'][-1]
            return ''
        s = re.sub(r'\{\{(?:color|colour|colored|TextColor|弹窗|黑幕|模糊|blur|强调|small|big|serif|Font|font)\|([^{}]*)\}\}', repl_wrapper, s)
        s = re.sub(r'\{\{(?:ruby|注音)\|([^{}|]*)\|[^{}]*\}\}', r'\1', s)
        s = re.sub(r'\{\{(?:mdi|fa|图标|icon)[^{}]*\}\}', '', s)
        s = re.sub(r'\{\{popup/range\|[^{}]*\}\}', '', s)
        s = re.sub(r'\{\{数量\|[^{}]*?\|([^{}]*)\}\}', r'\1', s)
        # correction template: first positional (unless only named 原文)
        def repl_xiuzheng(m):
            t = parse_template_content('修正|' + m.group(1))
            if t['pos']:
                return t['pos'][0]
            return t['named'].get('原文', '')
        s = re.sub(r'\{\{修正\|([^{}]*)\}\}', repl_xiuzheng, s)
        # term-like templates: first positional is display text
        s = re.sub(r'\{\{(?:异常效果|技能类型|特殊机制|术语|敌人|装置)\|([^{}|]*)[^{}]*\}\}', r'\1', s)
        s = re.sub(r'\{\{价格\|([^{}]*)\}\}', lambda m: ' '.join(x for x in m.group(1).split('|') if '=' not in x), s)
        if s == old:
            break
    # popups: drop template (or keep only when requested? default drop display-irrelevant note)
    if not keep_popup:
        s = re.sub(r'\{\{popup\|[^{}]*\}\}', '', s, flags=re.I)
    # remaining templates: remove, except simple variables -> ''
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:File|文件|Image|分类):[^\]]*\]\]', '', s, flags=re.I)
    s = re.sub(r'\[\[[^\]|#]*#[^\]|]*\|([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'\[\[([^\]]*)\]\]', r'\1', s)
    s = s.replace("'''", '').replace("''", '')
    s = _strip_html(s)
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r' *\n *', '\n', s)
    s = re.sub(r'\n{2,}', '\n', s)
    return s.strip()

def sv(s, keep_popup=False):
    return clean_wiki(s, keep_popup=keep_popup).strip()

def extract_section(text, heading):
    """Return body of a == heading == section (up to next heading of same or higher level)."""
    m = re.search(r'^(={2,6})\s*' + re.escape(heading) + r'\s*\1\s*$', text, re.M)
    if not m:
        return ''
    level = len(m.group(1))
    rest = text[m.end():]
    nxt = re.search(r'^={2,' + str(level) + r'}[^=\n].*?={2,' + str(level) + r'}\s*$', rest, re.M)
    return rest[:nxt.start()] if nxt else rest
