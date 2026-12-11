import json, os, shutil, re, sys
from pptx import Presentation
R=sys.argv[1]
prs=Presentation('/mnt/user-data/uploads/02__DI_Acciones_Inchcape_IRRP.pptx')
h={int(k):v for k,v in json.load(open('m2/hidden_map.json')).items()}
nes=json.load(open('m2/notes_es.json')); nen=json.load(open('m2/notes_en.json'))
os.makedirs(f'{R}/img/m2/es',exist_ok=True); os.makedirs(f'{R}/img/m2/en',exist_ok=True)
def section(s):
    for sh in s.shapes:
        if sh.has_text_frame:
            t=sh.text_frame.text.strip()
            if re.match(r'^(Nivel \d:|Bienvenido|Navegación|Elige tu programa)',t): return t.split('\n')[0]
    return ''
slides=[]; k=0; last=''
for i,s in enumerate(prs.slides,1):
    hid=s._element.get('show')=='0'
    sec=section(s) or last; last=sec
    d={'n':i,'section':sec,'hidden':hid,'es':nes.get(str(i),''),'en':nen.get(str(i),'')}
    if not hid:
        k+=1
        for L in ('es','en'):
            shutil.copy(f'm2/{L}/p{k:02d}.jpg',f'{R}/img/m2/{L}/s{i:02d}.jpg'); d[L+'_img']=f'img/m2/{L}/s{i:02d}.jpg'
    else:
        m=h[i]; d['from']=m
        if i==79:
            for L in ('es','en'):
                shutil.copy(f'var/{L}/p90.jpg',f'{R}/img/m2/{L}/s79.jpg'); d[L+'_img']=f'img/m2/{L}/s79.jpg'
            d['adapted']=True
        elif os.path.exists(f'{R}/img/m1/es/s{m:02d}.jpg'):
            d['es_img']=f'img/m1/es/s{m:02d}.jpg'; d['en_img']=f'img/m1/en/s{m:02d}.jpg'
        else:
            d['noimg']=True
    slides.append(d)
assert k==34, k
json.dump(slides,open(f'{R}/data_m2.json','w'),ensure_ascii=False,indent=0)
print(len(slides),'slides', sum(x['hidden'] for x in slides),'ocultos', [x['n'] for x in slides if x.get('noimg')])
