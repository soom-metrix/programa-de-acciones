import sys, zipfile, re
from lxml import etree
ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','p':'http://schemas.openxmlformats.org/presentationml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
def dump(path):
    z=zipfile.ZipFile(path)
    pres=etree.fromstring(z.read('ppt/presentation.xml'))
    rels=etree.fromstring(z.read('ppt/_rels/presentation.xml.rels'))
    rmap={r.get('Id'):r.get('Target') for r in rels}
    out=[]
    for i,s in enumerate(pres.find('p:sldIdLst',ns),1):
        t='ppt/'+rmap[s.get('{%s}id'%ns['r'])]
        x=etree.fromstring(z.read(t))
        paras=[]
        for p in x.iter('{%s}p'%ns['a']):
            tx=''.join(r.text or '' for r in p.iter('{%s}t'%ns['a'])).strip()
            if tx: paras.append(tx)
        # notes
        rp=t.replace('slides/','slides/_rels/')+'.rels'
        note=''
        try:
            rr=etree.fromstring(z.read(rp))
            for r in rr:
                if 'notesSlide' in r.get('Type'):
                    nt='ppt/'+r.get('Target').replace('../','')
                    nx=etree.fromstring(z.read(nt))
                    note='\n'.join(''.join(r.text or '' for r in p.iter('{%s}t'%ns['a'])) for p in nx.iter('{%s}p'%ns['a'])).strip()
        except KeyError: pass
        # media hashes
        media=[]
        try:
            rr=etree.fromstring(z.read(rp))
            for r in rr:
                if 'image' in r.get('Type') or 'media' in r.get('Type') or 'audio' in r.get('Type'):
                    tg=r.get('Target').replace('../','ppt/')
                    try: media.append(z.getinfo(tg).CRC)
                    except KeyError: pass
        except KeyError: pass
        out.append((i,x.get('show'),paras,note,sorted(media)))
    return out
import json
json.dump(dump(sys.argv[1]),open(sys.argv[2],'w'),ensure_ascii=False)
