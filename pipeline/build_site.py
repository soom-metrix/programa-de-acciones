"""Arma la carpeta del sitio: imágenes por slide y data.js.
Uso: python3 build_site.py MOD map.json notes_es.json notes_en.json es_dir en_dir pptx site_dir
"""
import sys, json, os, shutil, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pptx import Presentation
mod, mapf, nes, nen, esd, end, pptx, site = sys.argv[1:9]
mp = json.load(open(mapf)); NES = json.load(open(nes)); NEN = json.load(open(nen))
prs = Presentation(pptx)
hidden = {i for i, s in enumerate(prs.slides, 1) if s._element.get('show') == '0'}
# sección = título de cabecera de cada slide (texto del PPT)
def section(s):
    for sh in s.shapes:
        if sh.has_text_frame:
            t = sh.text_frame.text.strip()
            if re.match(r'^(Nivel \d:|Bienvenido|Navegación|Elige tu programa)', t): return t.split('\n')[0]
    return ''
secs = {i: section(s) for i, s in enumerate(prs.slides, 1)}
os.makedirs(f'{site}/img/{mod}/es', exist_ok=True); os.makedirs(f'{site}/img/{mod}/en', exist_ok=True)
slides = []
last = ''
for k, r in enumerate(mp, 1):
    n = r['slide']
    sec = secs.get(n) or last; last = sec
    shutil.copy(f'{esd}/p{k:02d}.jpg', f'{site}/img/{mod}/es/s{n:02d}.jpg')
    shutil.copy(f'{end}/p{k:02d}.jpg', f'{site}/img/{mod}/en/s{n:02d}.jpg')
    slides.append({'n': n, 'section': sec, 'hidden': n in hidden,
                   'es_img': f'img/{mod}/es/s{n:02d}.jpg', 'en_img': f'img/{mod}/en/s{n:02d}.jpg',
                   'es': NES.get(str(n), ''), 'en': NEN.get(str(n), '')})
json.dump(slides, open(f'{site}/data_{mod}.json', 'w'), ensure_ascii=False, indent=0)
print(mod, len(slides), 'slides; ocultos:', sorted(hidden))
