import json, os, sys
site = sys.argv[1]
MODS = [
  {'id': 'm1', 'short': 'M1', 'sub': 'Ruta PSP', 'title': 'Módulo 1 · Ruta PSP (Performance Share Plan)'},
  {'id': 'm2', 'short': 'M2', 'sub': 'Ruta IRRP', 'title': 'Módulo 2 · Ruta IRRP (Individual Recruitment and Retention Plan)',
   'pending': 'Pendiente de cargar: falta el PPT y el PDF del Módulo 2. Los slides ocultos del PPT (los que se repiten con el M1 en la ruta) aparecerán aquí con una banda amarilla de aviso.'},
]
for m in MODS:
    f = f"{site}/data_{m['id']}.json"
    m['slides'] = json.load(open(f)) if os.path.exists(f) else []
open(f'{site}/data.js', 'w').write('/* Generado por mk_data.py: no editar a mano */\nconst DATA = ' + json.dumps({'modules': MODS}, ensure_ascii=False) + ';\n')
print({m['id']: len(m['slides']) for m in MODS})
