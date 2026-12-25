import re

def find_templates(text):
    """Yield (start,end,content) for outermost templates."""
    i=0; n=len(text)
    while i<n:
        if text.startswith('{{',i):
            depth=0; j=i
            while j<n-1:
                if text.startswith('{{',j):
                    depth+=1; j+=2
                elif text.startswith('}}',j):
                    depth-=1; j+=2
                    if depth==0:
                        yield (i,j,text[i+2:j-2])
                        break
                else:
                    j+=1
            i=j
        else:
            i+=1

def split_top(s, sep='|'):
    parts=[]; buf=[]; i=0; n=len(s); depth_curly=0; depth_sq=0; depth_angle=0
    while i<n:
        if s.startswith('{{',i):
            depth_curly+=1; buf.append('{{'); i+=2; continue
        if s.startswith('}}',i):
            depth_curly=max(0,depth_curly-1); buf.append('}}'); i+=2; continue
        if s.startswith('[[',i):
            depth_sq+=1; buf.append('[['); i+=2; continue
        if s.startswith(']]',i):
            depth_sq=max(0,depth_sq-1); buf.append(']]'); i+=2; continue
        c=s[i]
        if c==sep and depth_curly==0 and depth_sq==0:
            parts.append(''.join(buf)); buf=[]; i+=1; continue
        buf.append(c); i+=1
    parts.append(''.join(buf))
    return parts

def parse_template_content(content):
    parts=split_top(content,'|')
    pos=[]; named={}; order=[]
    for p in parts:
        m=re.match(r'^([^=]+)=(.*)$',p,re.S)
        if m and not m.group(1).strip().startswith('['):
            k=m.group(1).strip(); named[k]=m.group(2); order.append(k)
        else:
            pos.append(p)
    return {'name':pos[0].strip() if pos else '', 'pos':[p.strip() for p in pos[1:]], 'named':named, 'order':order, 'raw':content}

def parse_events_wikitext(text):
    # find outer ISEvent template
    templates=[t for t in find_templates(text) if t[2].startswith('ISEvent|')]
    events=[]
    for _,_,content in templates:
        root=parse_template_content(content)
        # iterate named args that contain event blocks
        for key,val in root['named'].items():
            if not key.startswith('事件'): continue
            # all scene templates in val
            scenes=[]
            for s,e,c in find_templates(val):
                if c.startswith('ISEvent/scene') or c.startswith('ISEvent/scene|'):
                    scenes.append(parse_template_content(c))
            if not scenes: continue
            # parse each scene
            parsed_scenes=[]
            for sc in scenes:
                n=sc['named']
                # options
                opts=[]
                if '选项' in n:
                    for _,_,oc in find_templates(n['选项']):
                        if oc.startswith('ISEvent/choose'):
                            o=parse_template_content(oc)
                            on=o['named']
                            opts.append({
                                'mode': o['pos'][0] if len(o['pos'])>0 else '',
                                'label': o['pos'][1] if len(o['pos'])>1 else '',
                                'icon': o['pos'][2] if len(o['pos'])>2 else '',
                                'desc': on.get('desc1',''),
                                'desc2': on.get('desc2',''),
                                'dest': on.get('dest',''),
                                'subChoose': on.get('subChoose',''),
                            })
                parsed_scenes.append({'pos':sc['pos'],'named':{k:v for k,v in n.items() if k!='选项'},'options':opts,'raw':sc['raw']})
            events.append({'key':key,'scenes':parsed_scenes})
    return events
