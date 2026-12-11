import pymupdf as fitz, re, json
import os as _os
def _pdfs():
    # PDFS="a.pdf,b.pdf" (en orden); por defecto, los dos PDF del M1
    lst=_os.environ.get('PDFS','/mnt/user-data/uploads/d98ce604-M1_Acciones_Inchcape_Parte_1.pdf,/mnt/user-data/uploads/c4ea78f3-M1_Acciones_Inchcape_Parte_2.pdf').split(',')
    out=[];off=0
    for f in lst:
        out.append((f,off)); off+=fitz.open(f).page_count
    return out
PDFS=_pdfs()
def is_lorem(t):
    t=t.strip(); return 'consectetuer' in t or t.startswith(('Lorem','euismod','ipsum','nonummy','amet,'))
def fix(t): return t.replace('ﬁ','fi').replace('ﬂ','fl')
def fam(font):
    if 'Futura' in font and ('Bold' in font or 'Black' in font): return 'J'+('8' if 'Black' in font else '7')
    if 'Bold' in font: return 'AB'+('I' if 'Obl' in font else '')
    if 'Italic' in font or 'Obl' in font: return 'AI'
    return 'A'
def style(s): return (fam(s['font']), s['color'])
def span_seq(page):
    tt=page.get_texttrace(); out=[]
    for t in tt:
        for c in t['chars']:
            out.append((c[2][0],c[2][1],t['seqno']))
    return out
def seq_of(span,tt):
    # use origin of first non-space char from rawdict-like dict: approximate with span origin
    ox,oy=span['origin']
    best=None
    for x,y,sq in tt:
        dd=abs(x-ox)+abs(y-oy)
        if best is None or dd<best[0]: best=(dd,sq)
    return best[1] if best else -1
def get_lines(page):
    """split pymupdf lines at big horizontal gaps -> segments"""
    tt=span_seq(page)
    out=[]
    for b in page.get_text('dict')['blocks']:
        if b['type']!=0: continue
        for l in b['lines']:
            if abs(l['dir'][1])>0.01: continue
            seg=[]
            for s in l['spans']:
                if not s['text'].strip() and not seg: continue
                if seg and s['bbox'][0]-seg[-1]['bbox'][2] > 1.2*max(s['size'],seg[-1]['size']):
                    out.append(seg); seg=[]
                if s['text'].strip() or seg: seg.append(s)
            if seg: out.append(seg)
    lines=[]
    for seg in out:
        while seg and not seg[-1]['text'].strip(): seg.pop()
        if not seg: continue
        t=fix(''.join(s['text'] for s in seg))
        if is_lorem(t): continue
        r=fitz.Rect(seg[0]['bbox'])
        for s in seg[1:]: r|=fitz.Rect(s['bbox'])
        lead=len(seg[0]['text'])-len(seg[0]['text'].lstrip())
        if lead and len(seg[0]['text'].strip()):
            sp=seg[0]; frac=lead/len(sp['text'])
            r.x0=max(r.x0, sp['bbox'][0]+min(lead*0.28*sp['size'], frac*(sp['bbox'][2]-sp['bbox'][0])))
        size=max(s['size'] for s in seg if s['text'].strip())
        lines.append({'spans':seg,'rect':r,'size':size,'text':t,'seq':min(seq_of(x,tt) for x in seg)})
    lines.sort(key=lambda l:(round(l['rect'].y0),l['rect'].x0))
    return lines
def group(lines):
    paras=[]
    for ln in lines:
        best=None
        for p in paras:
            last=p['lines'][-1]
            if abs(last['size']-ln['size'])>0.12*ln['size']: continue
            ds=abs(last['seq']-ln['seq'])
            same=(style(last['spans'][-1])==style(ln['spans'][0]) or style(last['spans'][0])==style(ln['spans'][0])) and abs(last['size']-ln['size'])<0.5
            if ds>3 and not (same and ds<=40): continue
            ls=set(style(x) for x in last['spans'] if x['text'].strip()); ns=set(style(x) for x in ln['spans'] if x['text'].strip())
            if len(ls)==1 and len(ns)==1 and ls!=ns: continue
            gap=ln['rect'].y0-last['rect'].y1
            if gap< -0.3*ln['size'] or gap>0.55*ln['size']: continue
            # horizontal relation: overlap or same center or same left
            a,b=last['rect'],ln['rect']
            ov=min(a.x1,b.x1)-max(a.x0,b.x0)
            if ov< 0.3*min(a.width,b.width) and abs((a.x0+a.x1)/2-(b.x0+b.x1)/2)>20 and abs(a.x0-b.x0)>12: continue
            # same "kind": both bold-ish or allow mix? require same dominant family class letter
            best=p; break
        if best: best['lines'].append(ln)
        else: paras.append({'lines':[ln]})
    return paras
def para_info(p):
    spans=[s for l in p['lines'] for s in l['spans']]
    cnt={}
    for s in spans:
        if s['text'].strip(): cnt[style(s)]=cnt.get(style(s),0)+len(s['text'])
    base=max(cnt,key=cnt.get)
    styles=[base]; parts=[]
    for li,l in enumerate(p['lines']):
        for s in l['spans']:
            st=style(s); 
            if st not in styles: styles.append(st)
            parts.append((styles.index(st),fix(s['text'])))
        parts.append((None,' '))
    # build tagged string
    out=''; curst=0
    for st,t in parts:
        if st is None: out+=t; continue
        if st!=curst:
            if curst: out+=f'[/{curst}]'
            if st: out+=f'[{st}]'
            curst=st
        out+=t
    if curst: out+=f'[/{curst}]'
    out=re.sub(r'\s+',' ',out).strip()
    out=re.sub(r'\[(\d)\]\s*\[/\1\]','',out)
    out=re.sub(r'\s+(\[/\d\])',r'\1',out)
    out=re.sub(r'\s+',' ',out).strip()
    r=fitz.Rect(p['lines'][0]['rect'])
    for l in p['lines'][1:]: r|=l['rect']
    return {'es':out,'styles':styles,'rect':list(r),'size':p['lines'][0]['size'],'nlines':len(p['lines'])}
def all_pages():
    for f,off in PDFS:
        d=fitz.open(f)
        for i,pg in enumerate(d,1):
            yield off+i, d, pg
if __name__=='__main__':
    res={}; uniq={}
    for n,d,pg in all_pages():
        ps=[para_info(p) for p in group(get_lines(pg))]
        res[n]=[{'es':x['es'],'rect':[round(v,1) for v in x['rect']]} for x in ps]
        for x in ps: uniq.setdefault(x['es'],n)
    json.dump(res,open('paras.json','w'),ensure_ascii=False,indent=0)
    print(len(uniq))
    with open('uniq_paras.txt','w') as fh:
        for t,n in uniq.items(): fh.write(f'{n}\t{t}\n')
