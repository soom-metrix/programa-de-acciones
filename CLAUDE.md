# Inchcape · Programa de Acciones — Revisión ES / EN (memoria del proyecto)

Lee este archivo antes de tocar nada. Usuaria: habla español; mantener lenguaje profesional y no dirigirse a ella por su nombre.

## Qué es
Curso e-learning de Inchcape «Entendiendo tus planes de acciones de Inchcape» (en inglés: «Understanding your Inchcape share plans»).
Base en **español**; se tradujo al **inglés**. Dos módulos:
- **M1 · Ruta PSP** (Performance Share Plan) — PPT `01__DI_Acciones_Inchcape_PSP.pptx` + PDF en dos partes (`M1_Acciones_Inchcape_Parte_1/2.pdf`). 93 slides en el PPT; 91 en el PDF (el slide 21 está vacío y el 93 es solo sonido de cierre).
- **M2 · Ruta IRRP** (Individual Recruitment and Retention Plan) — PPT `02__DI_Acciones_Inchcape_IRRP.pptx` (81 slides, 47 ocultos) + PDF `M2_Acciones_Inchcape.pdf` (34 páginas = solo los slides visibles). La página muestra los 81 slides en el orden del PPT.

La entrega es una página de revisión en GitHub Pages (mismo modelo que `soom-metrix/inchcape-reward`): español a la izquierda, inglés a la derecha, una fila por slide con la imagen y la locución debajo, comentarios del revisor (clic = pin, arrastre = área con captura) que se guardan en una hoja de Google compartida. La usuaria pidió quitar exportar/copiar/importar y los issues de GitHub: todo queda en la hoja.

## Idioma de la interfaz
Los revisores hablan inglés: **todas las indicaciones de la página van en inglés** (guía, botones, nota de slides ocultos, secciones). El contenido de los slides sigue en ES (izquierda) / EN (derecha).

## Regla de slides ocultos (M2)
En el PPT del M2 hay slides ocultos (`show="0"`) porque se repiten con el M1 en la ruta, pero el colaborador que elija esa ruta sí los ve.
`build_site.py` los detecta solo y la página les pone una banda amarilla con la nota (ES/EN) definida en `HIDDEN_NOTE` de `index.html`.
El PDF del M2 no trae los ocultos: su imagen se toma del slide equivalente del M1 (`pipeline/m2/hidden_map.json`, slide M2 → slide M1) y la banda indica de qué slide del M1 sale. Excepciones: slide 79 (imagen del M1 adaptada con «Ruta IRRP» / «Conocer la Ruta PSP», generada con `render_en.py` y diccionarios variantes) y slide 81 (solo sonido de cierre, sin imagen). La locución de los ocultos es la del PPT del M2 (idéntica a la del M1).

## Estructura del repo
- `index.html` – página de revisión (lee `data.js`). Configuración arriba del `<script>`: `STORE_KEY` (v2 desde la entrega al cliente: reinicia el almacenamiento local), `REPO`, `HIDDEN_NOTE`.
- `data.js` – generado por `pipeline/mk_data.py` a partir de `data_<mod>.json`. No editar a mano.
- `img/<mod>/es|en/sNN.jpg` – imágenes por número de slide del PPT (1600×900).
- `pipeline/` – scripts (PyMuPDF): `paras.py` (agrupa líneas del PDF en párrafos con estilos `[1]…[/1]`), `render_en.py` (reemplaza los textos en el PDF y exporta las imágenes EN), `render.py` (imágenes ES), `mapping.py` (página del PDF ↔ slide del PPT), `build_tr.py`, `build_site.py`, `mk_data.py`; `fonts/` (TeX Gyre Adventor ≈ ITC Avant Garde; Jost ≈ Futura).
- `pipeline/m1/` – **fuente de verdad del M1**: `tr_src.txt` (id ⇥ inglés; `=` = igual al original; `\n` = salto de línea; vacío = borrar), `uniq_paras.txt` (id ⇥ página ⇥ texto ES), `overrides.json` (alineación forzada por párrafo), `notes_es.json` / `notes_en.json` (locución por número de slide), `map.json` (página → slide), `report_en.json` (último informe de render).

## Cómo cambiar una traducción (M1)
1. Editar `pipeline/m1/tr_src.txt` (texto en pantalla; conservar las etiquetas `[1]…[/1]`) y/o `notes_en.json` (locución).
2. Desde `pipeline/m1`: `python3 ../build_tr.py` → `python3 -I ../render_en.py tr_en.json /tmp/en` (~2 min; los PDF del M1 se pasan con la variable `PDFS="parte1.pdf,parte2.pdf"`).
3. `python3 -I ../build_site.py m1 map.json notes_es.json notes_en.json <dir_es> /tmp/en <pptx> ../..` y `python3 ../mk_data.py ../..`.
4. Revisar visualmente las imágenes cambiadas y publicar (commit + push a `main`).

## M2 (cómo se generó / cómo regenerarlo)
1. En `pipeline/m2/`: `PDFS=<pdf M2> python3 -I ../paras.py` → `uniq_paras.txt`; `tr_src.txt` reutiliza las traducciones del M1 y `tr_new.txt` tiene las nuevas; `python3 ../build_tr.py`.
2. `NORASTER=1 PDFS=<pdf M2> python3 -I ../render_en.py tr_en.json <dir_en>` (NORASTER: los títulos rasterizados solo existen en el M1) y `render.py` para el ES.
3. `python3 -I ../build_m2.py <raíz del repo>` (página k del PDF = k-ésimo slide visible del PPT) y `python3 ../mk_data.py <raíz del repo>`.

## Reglas y trampas aprendidas
- Los PDF traen texto real (fuentes ITC Avant Garde / Futura). El render detecta capas: no traduce el texto que queda **debajo** de ventanas emergentes (queda en español, atenuado) y respeta el color atenuado de los textos «bloqueados».
- Títulos rasterizados (cada letra es una imagen): portada (slide 3) y cierre (slide 92). Se tapan con la franja azul marino y se redibujan en `RASTER_TITLES` de `render_en.py`.
- El placeholder «Lorem ipsum» de la barra de subtítulos es parte del diseño original: no se traduce.
- Terminología usada (UK English): Performance Share Plan, Recruitment and Retention Plan, nil-cost options, vesting, exercise, dividend equivalents, Remuneration Committee, Good/Bad Leaver, Malus and Clawback, Change of control, Shares Admin, EquatePlus, Share Purchase Account, Exercise and sell / Exercise and hold. El cliente podría tener su propio glosario.
- Errores de origen en el M2 (ES): slide 22 dice «de manera individua» (falta la l); slide 33 dice «Premio PSP otorgado» en la ruta IRRP; slide 43 (oculto) dice «Has completado el Nivel 1» al cerrar el Nivel 2 (en la locución); los slides 61-65 del PPT dicen «Test Drive “Toma el control”» pero el diseño usa «Pon en práctica tus decisiones». En inglés se tradujo tal cual el PDF.
- Error de origen en el slide 76 (ES): la viñeta «Declaración indebida de resultados • financieros» está partida en dos; en inglés se unió.
- Los comentarios se guardan en la hoja de Google «Entendiendo tus planes de acciones de Inchcape» (antes «Inchcape Share Plans – Review comments»; en la carpeta de Drive «01. Cronograma», ID `1rNCVrcQGVIJD0vxtEejvfmvxxjjMKuHs3veyx5mJgPo`, pestaña «Comments») mediante el Apps Script «Inchcape Share Plans - Review sync» (cuenta consultoria@soommetrix.com; código en `pipeline/apps_script.gs`; `SHEET_URL`/`SHEET_TOKEN` en `index.html`). Las capturas van a la carpeta de Drive «Respuestas - Entendiendo tus planes de acciones de Inchcape» (antes «Inchcape Share Plans - Screenshots»; dentro de «01. Cronograma», ID `1CUUSRghRc39fP0zfZoKK5SoqgYVly043`). Desde la versión 2 del script (12/12/2026) la carpeta se ubica por ID (`FOLDER_ID`), así que se puede renombrar o mover. La página sincroniza cada 30 s; el `localStorage` queda como respaldo; no hay botones de exportar ni enlaces a issues (todo queda en la hoja). Si se cambia el script, hay que publicar una nueva versión en Implementar → Gestionar implementaciones (la URL /exec se mantiene).
- **Actualización del M1 con el PPT v2** (`01__DI_Acciones_Inchcape_PSP_2.pptx`, 11/12/2026): cambiaron los slides 13, 21, 22, 27, 28, 30, 31, 32, 36, 45, 46 y 51 (métricas según el año de otorgamiento: «Antes de 2026» / «Desde 2026»). No hubo PDF nuevo: el PPT trae la captura del diseño con recuadros amarillos encima. Las imágenes se generaron con `pipeline/m1/ppt_v2/` (LibreOffice + Century Gothic→TeX Gyre Adventor): recuadros amarillos pegados sobre las imágenes ES/EN de la página (`build_decks.py`); slides 21-22 (pantalla nueva, maqueta del PPT) renderizados del PPT, con «Your progress» redibujado (`fixprog.py`); slides 45-46 (≠ y tarjetas movidas) con la captura nueva y el texto EN pegado (`comp4546.py`). El slide 21 ya no está vacío: se agregó a mano en `data_m1.json` (si se vuelve a correr `build_site.py`, hay que reponerlo). Locución actualizada en `notes_es/en.json`. El M2 no se tocó: sus ocultos apuntan directamente a los archivos de imagen del M1 (`data_m2.json`), así que los ocultos 13, 34 y 35 ya muestran los cambios. PPT v3 del M2 (`02__DI_Acciones_Inchcape_IRRP_3.pptx`): los ocultos traen ahora las capturas del diseño final (iguales a las que ya muestra la página); el único cambio de contenido fue la locución del slide 13 (oculto), ya aplicada en ES y EN.
- En el PPT v2 del M1 aún dicen «cuatro métricas» la locución del slide 37 y la tarjeta «Inicio del desempeño» del slide 52: la usuaria pidió dejarlos tal cual el PPT.
- Las traducciones son de IA con una pasada de estilo nativo (UK English); no afirmar que fueron revisadas por nativos humanos.
