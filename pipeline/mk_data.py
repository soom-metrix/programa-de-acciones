import json, os, sys
site = sys.argv[1]
MODS = [
  {'id': 'm1', 'short': 'M1', 'sub': 'PSP Route', 'title': 'Module 1 · PSP Route (Performance Share Plan)'},
  {'id': 'm2', 'short': 'M2', 'sub': 'IRRP Route', 'title': 'Module 2 · IRRP Route (Individual Recruitment and Retention Plan)',
   'pending': 'Pending upload.'},
]
TR = {}
for p in (f'{site}/pipeline/m1/tr_en.json', f'{site}/pipeline/m2/tr_en.json'):
    if os.path.exists(p): TR.update(json.load(open(p)))
TR['Nivel 4: Test Drive “Toma el control”'] = 'Level 4: Test Drive “Take control”'
for m in MODS:
    f = f"{site}/data_{m['id']}.json"
    m['slides'] = json.load(open(f)) if os.path.exists(f) else []
    import time
    V = time.strftime('%Y%m%d%H%M')
    for s in m['slides']:
        for key in ('es_img', 'en_img'):
            if s.get(key):
                s[key] = s[key].split('?')[0] + '?v=' + V
        if s.get('section'):
            s['section'] = TR.get(s['section'], s['section'])
open(f'{site}/data.js', 'w').write('/* Generado por mk_data.py: no editar a mano */\nconst DATA = ' + json.dumps({'modules': MODS}, ensure_ascii=False) + ';\n')
print({m['id']: len(m['slides']) for m in MODS})
