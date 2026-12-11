# Inchcape · Programa de Acciones — Revisión ES / EN (memoria del proyecto)

Lee este archivo antes de tocar nada. Usuaria: habla español; mantener lenguaje profesional y no dirigirse a ella por su nombre.

## Qué es
Curso e-learning de Inchcape «Entendiendo tus planes de acciones de Inchcape» (en inglés: «Understanding your Inchcape share plans»).
Base en **español**; se tradujo al **inglés**. Dos módulos:
- **M1 · Ruta PSP** (Performance Share Plan) — PPT `01__DI_Acciones_Inchcape_PSP.pptx` + PDF en dos partes (`M1_Acciones_Inchcape_Parte_1/2.pdf`). 93 slides en el PPT; 91 en el PDF (el slide 21 está vacío y el 93 es solo sonido de cierre).
- **M2 · Ruta IRRP** (Individual Recruitment and Retention Plan) — **pendiente**: falta recibir su PPT y su PDF.

La entrega es una página de revisión en GitHub Pages (mismo modelo que `soom-metrix/inchcape-reward`): español a la izquierda, inglés a la derecha, una fila por slide con la imagen y la locución debajo, comentarios del revisor (clic = pin, arrastre = área con captura), exportación CSV/JSON/copiar e issue de GitHub por comentario.

## Regla de slides ocultos (M2)
En el PPT del M2 hay slides ocultos (`show="0"`) porque se repiten con el M1 en la ruta, pero el colaborador que elija esa ruta sí los ve.
`build_site.py` los detecta solo y la página les pone una banda amarilla con la nota (ES/EN) definida en `HIDDEN_NOTE` de `index.html`.
Para el M2 hay que exportar también los slides ocultos al PDF (o pedir un PDF que los incluya).

## Estructura del repo
- `index.html` – página de revisión (lee `data.js`). Configuración arriba del `<script>`: `STORE_KEY`, `REPO`, `HIDDEN_NOTE`.
- `data.js` – generado por `pipeline/mk_data.py` a partir de `data_<mod>.json`. No editar a mano.
- `img/<mod>/es|en/sNN.jpg` – imágenes por número de slide del PPT (1600×900).
- `pipeline/` – scripts (PyMuPDF): `paras.py` (agrupa líneas del PDF en párrafos con estilos `[1]…[/1]`), `render_en.py` (reemplaza los textos en el PDF y exporta las imágenes EN), `render.py` (imágenes ES), `mapping.py` (página del PDF ↔ slide del PPT), `build_tr.py`, `build_site.py`, `mk_data.py`; `fonts/` (TeX Gyre Adventor ≈ ITC Avant Garde; Jost ≈ Futura).
- `pipeline/m1/` – **fuente de verdad del M1**: `tr_src.txt` (id ⇥ inglés; `=` = igual al original; `\n` = salto de línea; vacío = borrar), `uniq_paras.txt` (id ⇥ página ⇥ texto ES), `overrides.json` (alineación forzada por párrafo), `notes_es.json` / `notes_en.json` (locución por número de slide), `map.json` (página → slide), `report_en.json` (último informe de render).

## Cómo cambiar una traducción (M1)
1. Editar `pipeline/m1/tr_src.txt` (texto en pantalla; conservar las etiquetas `[1]…[/1]`) y/o `notes_en.json` (locución).
2. Desde `pipeline/m1`: `python3 ../build_tr.py` → `python3 -I ../render_en.py tr_en.json /tmp/en` (~2 min; los PDF del M1 se pasan con la variable `PDFS="parte1.pdf,parte2.pdf"`).
3. `python3 -I ../build_site.py m1 map.json notes_es.json notes_en.json <dir_es> /tmp/en <pptx> ../..` y `python3 ../mk_data.py ../..`.
4. Revisar visualmente las imágenes cambiadas y publicar (commit + push a `main`).

## Cómo cargar el M2
1. `PDFS=…` con el/los PDF del M2; `python3 ../paras.py` en `pipeline/m2/` genera `uniq_paras.txt`; traducir en `tr_src.txt` (reutilizar las del M1: muchos textos se repiten).
2. `mapping.py` (ajustar rutas) → `map.json`; notas del PPT → `notes_es.json`, traducir a `notes_en.json`.
3. `render.py` (ES) y `render_en.py` (EN), `build_site.py m2 …`, `mk_data.py`.

## Reglas y trampas aprendidas
- Los PDF traen texto real (fuentes ITC Avant Garde / Futura). El render detecta capas: no traduce el texto que queda **debajo** de ventanas emergentes (queda en español, atenuado) y respeta el color atenuado de los textos «bloqueados».
- Títulos rasterizados (cada letra es una imagen): portada (slide 3) y cierre (slide 92). Se tapan con la franja azul marino y se redibujan en `RASTER_TITLES` de `render_en.py`.
- El placeholder «Lorem ipsum» de la barra de subtítulos es parte del diseño original: no se traduce.
- Terminología usada (UK English): Performance Share Plan, Recruitment and Retention Plan, nil-cost options, vesting, exercise, dividend equivalents, Remuneration Committee, Good/Bad Leaver, Malus and Clawback, Change of control, Shares Admin, EquatePlus, Share Purchase Account, Exercise and sell / Exercise and hold. El cliente podría tener su propio glosario.
- Error de origen en el slide 76 (ES): la viñeta «Declaración indebida de resultados • financieros» está partida en dos; en inglés se unió.
- Los comentarios se guardan en el `localStorage` del navegador de cada revisor (GitHub Pages no puede escribir en el repo). Se envían con Exportar/Copiar o como issue (etiqueta `review`).
- Las traducciones son de IA; no afirmar que fueron revisadas por nativos.
