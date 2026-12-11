"""Genera la versión en inglés de cada página del PDF reemplazando los párrafos de texto.
Uso: python3 render_en.py tr_en.json outdir [paginas...]
"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pymupdf as fitz
import paras as P
import numpy as np

FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
ARC = fitz.Archive(FD)
FACES = '''
@font-face{font-family:Adv;src:url(texgyreadventor-regular.otf);}
@font-face{font-family:Adv;font-weight:bold;src:url(texgyreadventor-bold.otf);}
@font-face{font-family:Adv;font-style:italic;src:url(texgyreadventor-italic.otf);}
@font-face{font-family:Adv;font-weight:bold;font-style:italic;src:url(texgyreadventor-bolditalic.otf);}
@font-face{font-family:Jost;font-weight:bold;font-style:italic;src:url(Jost-700-Italic.ttf);}
@font-face{font-family:Jost8;font-weight:bold;font-style:italic;src:url(Jost-800-Italic.ttf);}
'''
FAMCSS = {
    'A': 'font-family:Adv;font-weight:normal;font-style:normal',
    'AB': 'font-family:Adv;font-weight:bold;font-style:normal',
    'AI': 'font-family:Adv;font-weight:normal;font-style:italic',
    'ABI': 'font-family:Adv;font-weight:bold;font-style:italic',
    'J7': 'font-family:Jost;font-weight:bold;font-style:italic',
    'J8': 'font-family:Jost8;font-weight:bold;font-style:italic',
}


def rgb(c):
    return ((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255


def hexs(t):
    return '#%02x%02x%02x' % tuple(round(max(0, min(1, v)) * 255) for v in t)


def tag_html(s):
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    s = re.sub(r'\[(\d)\]', r'<span class="s\1">', s)
    s = re.sub(r'\[/\d\]', '</span>', s)
    s = s.replace('\n', '<br>')
    return s


def occlusion(page, para_lines, rect):
    """Devuelve ('ok'|'hidden', lista de capas semitransparentes encima)."""
    seq = max(l['seq'] for l in para_lines)
    log = page.get_bboxlog()
    drawings = {d['seqno']: d for d in page.get_drawings() if d.get('fill') is not None}
    area = rect.get_area() or 1
    dims = []
    for i in range(seq + 1, len(log)):
        typ, r = log[i]
        r = fitz.Rect(r)
        inter = (r & rect).get_area() if r.intersects(rect) else 0
        if inter <= 0:
            continue
        if typ == 'fill-image':
            if inter > 0.25 * area:
                return 'hidden', dims
        elif typ == 'fill-path':
            d = drawings.get(i)
            op = d.get('fill_opacity', 1) if d else 1
            if op is None: op = 1
            if op >= 0.99:
                if inter > 0.25 * area:
                    return 'hidden', dims
            elif op > 0.02 and inter > 0.8 * area and d is not None:
                dims.append((d['fill'], op))
        elif typ == 'fill-shade':
            if inter > 0.5 * area:
                return 'hidden', dims
    return 'ok', dims


def blend(col, dims):
    c = list(rgb(col))
    for f, a in dims:
        c = [c[k] * (1 - a) + f[k] * a for k in range(3)]
    return hexs(c)


def pix_np(page):
    pm = page.get_pixmap(alpha=False)
    return np.frombuffer(pm.samples, dtype=np.uint8).reshape(pm.height, pm.width, pm.n)[:, :, :3].astype(np.int16)


def visibility(doc, pno, groups):
    """Compara la página con y sin texto: visibilidad por línea y color efectivo por estilo."""
    page = doc[pno]
    orig = pix_np(page)
    tmpd = fitz.open()
    tmpd.insert_pdf(doc, from_page=pno, to_page=pno)
    tpg = tmpd[0]
    for g in groups:
        for l in g['lines']:
            for s in l['spans']:
                tpg.add_redact_annot(fitz.Rect(s['bbox']))
    tpg.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)
    notx = pix_np(tpg)
    tmpd.close()
    diff = np.abs(orig - notx).max(axis=2)
    H, W = diff.shape

    def reg(r):
        x0, y0, x1, y1 = max(0, int(r.x0)), max(0, int(r.y0)), min(W, int(r.x1) + 1), min(H, int(r.y1) + 1)
        return slice(y0, y1), slice(x0, x1)
    res = []
    for g in groups:
        vis = []
        allv = []
        for l in g['lines']:
            sy, sx = reg(l['rect'])
            d = diff[sy, sx]
            # tinta esperada: aprox. 8% del área para texto visible
            vis.append(float((d > 40).mean()) if d.size else 0.0)
            if d.size: allv.append(d.ravel())
        cols = {}
        for l in g['lines']:
            for s in l['spans']:
                if not s['text'].strip():
                    continue
                st = P.style(s)
                sy, sx = reg(fitz.Rect(s['bbox']))
                d = diff[sy, sx]
                if d.size == 0 or d.max() < 40:
                    continue
                m = d >= max(40, 0.75 * d.max())
                px = orig[sy, sx][m]
                cols.setdefault(st, []).append(np.median(px, axis=0))
        eff = {k: hexs(tuple(np.median(np.array(v), axis=0) / 255)) for k, v in cols.items()}
        con = float(np.percentile(np.concatenate(allv), 98)) if allv else 0.0
        ink = int(sum(int((a > 40).sum()) for a in allv))
        res.append((vis, eff, con, ink))
    return res


def containers(page):
    out = []
    for d in page.get_drawings():
        if d.get('fill') is None:
            continue
        r = d['rect']
        if r.width < 20 or r.height < 12:
            continue
        out.append((d['seqno'], r))
    return out


def find_container(conts, rect, seq):
    best = None
    for sq, r in conts:
        if sq > seq:
            continue
        if r.x0 <= rect.x0 + 2 and r.x1 >= rect.x1 - 2 and r.y0 <= rect.y0 + 4 and r.y1 >= rect.y1 - 4:
            a = r.get_area()
            if best is None or a < best[0]:
                best = (a, r)
    return best[1] if best else None


def render_page(page, tr, report, n, groups, visinfo, skipset, ovr, seen=()):
    conts = containers(page)
    plan = []
    rects = []
    for g in groups:
        r = fitz.Rect(g['lines'][0]['rect'])
        for l in g['lines'][1:]:
            r |= l['rect']
        rects.append((r, min(l['seq'] for l in g['lines']), max(l['seq'] for l in g['lines'])))
    under = set()
    for i, (ri, a0, a1) in enumerate(rects):
        for j, (rj, b0, b1) in enumerate(rects):
            if i == j:
                continue
            if b0 <= a1 + 3 and not (j in seen and i not in seen):
                continue
            if ri.intersects(rj):
                inter = (ri & rj).get_area()
                if inter > 0.08 * min(ri.get_area(), rj.get_area()):
                    if i in seen or j not in seen:
                        under.add(i)
                    else:
                        under.add(j)
                    break
    for gi, (g, (vis, eff, con, ink)) in enumerate(zip(groups, visinfo)):
        info = P.para_info(g)
        es = info['es']
        en = tr.get(es)
        if en is None:
            report.append((n, 'MISSING', es[:70]))
            continue
        if (en == es and not os.environ.get('FORCE')) or en == '=':
            continue
        rect = fitz.Rect(info['rect'])
        if os.environ.get('CONLOG'): report.append((n, 'CON', round(con), es[:40]))
        if gi in under:
            report.append((n, 'UNDER-KEPT', es[:50]))
            continue
        if gi in skipset:
            report.append((n, 'OVERLAID-KEPT', round(con), es[:50]))
            continue
        if con < 25:
            report.append((n, 'INVISIBLE-SKIP', round(con), es[:50]))
            continue
        nvis = sum(1 for v in vis if v > 0.01)
        if nvis == 0:
            report.append((n, 'HIDDEN-SKIP', es[:60]))
            continue
        if nvis < len(vis):
            report.append((n, 'PARTIAL-KEPT', es[:60]))
            continue
        plan.append((g, info, en, rect, eff))
        for l in g['lines']:
            for s in l['spans']:
                b = fitz.Rect(s['bbox'])
                h = b.height
                page.add_redact_annot(fitz.Rect(b.x0, b.y0 + 0.30 * h, b.x1, b.y1 - 0.30 * h))
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)
    tmp = fitz.open()
    tp = tmp.new_page(width=page.rect.width, height=page.rect.height)
    for g, info, en, rect, eff in plan:
        if en.strip() == '':
            continue
        lines_ = g['lines']
        styles = info['styles']
        size0 = info['size']
        # line pitch
        ys = []
        for l in lines_:
            y = l['rect'].y0
            if not ys or y - ys[-1] > 0.5 * l['size']:
                ys.append(y)
        pitch = (ys[-1] - ys[0]) / (len(ys) - 1) if len(ys) > 1 else size0 * 1.22
        # alignment
        x0s = [l['rect'].x0 for l in lines_]
        x1s = [l['rect'].x1 for l in lines_]
        cx = [(a + b) / 2 for a, b in zip(x0s, x1s)]
        if len(ys) > 1:
            if max(x0s) - min(x0s) < 8:
                align = 'left'
            elif max(cx) - min(cx) < 14:
                align = 'center'
            elif max(x1s) - min(x1s) < 8:
                align = 'right'
            else:
                align = 'left'
        else:
            align = 'center'
        st0 = styles[0]
        fam0 = st0[0]
        is_title = fam0.startswith('J')
        o = ovr.get(info['es'], {})
        seqmax = max(l['seq'] for l in lines_)
        cont = find_container(conts, rect, seqmax)
        W = page.rect.width
        if len(ys) == 1 and is_title:
            align = 'left'
            box = fitz.Rect(rect.x0, rect.y0 - 1, min(W - 300, rect.x0 + rect.width * 1.3), rect.y1 + 1)
            if box.width < rect.width: box = fitz.Rect(rect.x0, rect.y0 - 1, rect.x1, rect.y1 + 1)
        elif len(ys) == 1:
            if cont is not None and cont.width < max(3.2 * rect.width, rect.width + 260):
                cc = (cont.x0 + cont.x1) / 2
                lc = (rect.x0 + rect.x1) / 2
                if abs(cc - lc) < max(8, 0.07 * cont.width):
                    align = 'center'
                elif abs((cont.x1 - rect.x1) - 0) < 10 and rect.x0 - cont.x0 > 20:
                    align = 'right'
                else:
                    align = 'left'
                inner = fitz.Rect(cont.x0 + 6, rect.y0 - 1, cont.x1 - 6, rect.y1 + 1)
                if align == 'center':
                    box = inner
                elif align == 'left':
                    box = fitz.Rect(rect.x0, rect.y0 - 1, cont.x1 - 6, rect.y1 + 1)
                else:
                    box = fitz.Rect(cont.x0 + 6, rect.y0 - 1, rect.x1, rect.y1 + 1)
            else:
                align = 'left'
                ext = 0.12 * rect.width + 8
                box = fitz.Rect(rect.x0, rect.y0 - 1, rect.x1 + ext, rect.y1 + 1)
        else:
            padx = 0.04 * rect.width + 4
            if align == 'left':
                box = fitz.Rect(rect.x0, rect.y0 - 1, rect.x1 + padx, rect.y1 + 1)
            elif align == 'right':
                box = fitz.Rect(rect.x0 - padx, rect.y0 - 1, rect.x1, rect.y1 + 1)
            else:
                box = fitz.Rect(rect.x0 - padx, rect.y0 - 1, rect.x1 + padx, rect.y1 + 1)
            if cont is not None:
                box = fitz.Rect(max(box.x0, cont.x0 + 4), box.y0, min(box.x1, cont.x1 - 4), box.y1)
                if box.width < rect.width:
                    box = fitz.Rect(rect.x0 - 1, box.y0, rect.x1 + 1, box.y1)
        if 'align' in o:
            align = o['align']
            if align == 'right':
                box = fitz.Rect(rect.x0 - 0.5 * rect.width, box.y0, rect.x1, box.y1)
        if 'box' in o:
            box = fitz.Rect(o['box'])
        box &= fitz.Rect(2, 0, W - 2, page.rect.height)
        cssbase = FACES
        cols = [eff.get(st) or hexs(rgb(st[1])) for st in styles]

        def css_for(sz, al):
            c = cssbase + f"body{{{FAMCSS[fam0]};font-size:{sz:.2f}pt;color:{cols[0]};text-align:{al};line-height:{pitch * sz / size0:.2f}pt;margin:0;padding:0}}"
            for k, st in enumerate(styles[1:], 1):
                c += f" .s{k}{{{FAMCSS[st[0]]};color:{cols[k]}}}"
            return c
        html = tag_html(en)
        variants = [(box, align)]
        if len(ys) == 1 and not is_title:
            # una sola línea: dejar crecer horizontalmente si el original estaba alineado a la izquierda
            pass
        best = None
        for vbox, val in variants:
            for extra in ((0,) if is_title or len(ys) == 1 else (0, 0.5, 1.0)):
                b2 = fitz.Rect(vbox.x0, vbox.y0 - pitch * extra / 2, vbox.x1, vbox.y1 + pitch * extra / 2)
                sz = size0
                ok = False
                while sz >= size0 * 0.55:
                    sp, sc = tp.insert_htmlbox(b2, html, css=css_for(sz, val), archive=ARC, scale_low=1)
                    if sp >= 0:
                        ok = True
                        break
                    sz *= 0.96
                if not ok:
                    continue
                cand = (sz / size0, extra, b2, sz, sp, val)
                if best is None or cand[0] > best[0] + 0.03:
                    best = cand
                if cand[0] >= 0.97:
                    break
        if best is None:
            report.append((n, 'OVERFLOW', en[:60]))
            continue
        ratio, extra, b2, sz, sp, val = best
        dy = sp / 2 if sp > 0 else 0
        page.insert_htmlbox(fitz.Rect(b2.x0, b2.y0 + dy, b2.x1, b2.y1 + dy), html, css=css_for(sz, val), archive=ARC, scale_low=1)
        if ratio < 0.82:
            report.append((n, 'SMALL', round(ratio, 2), en[:50]))
    tmp.close()


# Títulos rasterizados (cada letra es una imagen): se borran y se redibujan en inglés
RASTER_TITLES = {
    3: {'band': (180, 285, 1650, 490), 'lines': [('UNDERSTANDING YOUR', 269, 291, 367), ('INCHCAPE SHARE PLANS', 243, 407, 482)],
        'grad': ((236, 232, 0), (120, 196, 60)), 'outline': None, 'maxx': 1590,
        'cover': [((266, 287, 1614, 371), (0, 34, 56)), ((240, 403, 1596, 486), (0, 34, 56))]},
    91: {'band': (80, 705, 1110, 795), 'lines': [('CONGRATULATIONS', 102, 715, 789)],
         'grad': ((240, 230, 0), (20, 190, 230)), 'outline': (10, 30, 52), 'maxx': 1080,
         'cover_poly': [[(96, 700), (1118, 700), (1098, 804), (76, 804)], (10, 30, 52)]},
}


def strip_title_images(page, n):
    t = None if os.environ.get('NORASTER') else RASTER_TITLES.get(n)
    if not t:
        return
    band = fitz.Rect(t['band'])
    for info in page.get_image_info(xrefs=True):
        r = fitz.Rect(info['bbox'])
        if r.is_empty or not info.get('xref'):
            continue
        if band.contains(r) and r.width < 130 and 60 < r.height < 90:
            try:
                page.delete_image(info['xref'])
            except Exception as e:
                print('no se pudo borrar', n, info['xref'], e)


def draw_raster_title(path, n):
    t = None if os.environ.get('NORASTER') else RASTER_TITLES.get(n)
    if not t:
        return
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(path).convert('RGB')
    k = im.width / 1920
    dr = ImageDraw.Draw(im)
    for rc, col in t.get('cover', []):
        dr.rectangle([v * k for v in rc], fill=col)
    if t.get('cover_poly'):
        pts, col = t['cover_poly']
        dr.polygon([(x * k, y * k) for x, y in pts], fill=col)
    for text, x0, y0, y1 in t['lines']:
        h = (y1 - y0) * k
        size = int(h * 1.18)
        maxw = (t['maxx'] - x0) * k
        while True:
            font = ImageFont.truetype(os.path.join(FD, 'Jost-800-Italic.ttf'), size)
            bb = font.getbbox(text)
            if bb[2] - bb[0] <= maxw or size < 10:
                break
            size -= 1
        bb = font.getbbox(text)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        X = int(x0 * k) - bb[0]
        Y = int(y0 * k + (h - th) / 2) - bb[1]
        mask = Image.new('L', im.size, 0)
        ImageDraw.Draw(mask).text((X, Y), text, font=font, fill=255)
        if t['outline']:
            om = Image.new('L', im.size, 0)
            ImageDraw.Draw(om).text((X, Y), text, font=font, fill=255, stroke_width=max(3, int(size * 0.07)), stroke_fill=255)
            im.paste(Image.new('RGB', im.size, t['outline']), (0, 0), om)
        top = int(Y + bb[1]); bot = int(Y + bb[3])
        grad = Image.new('RGB', im.size, t['grad'][0])
        gd = ImageDraw.Draw(grad)
        c0, c1 = t['grad']
        for yy in range(top, bot + 1):
            a = (yy - top) / max(1, bot - top)
            gd.line([(0, yy), (im.width, yy)], fill=tuple(int(c0[i] * (1 - a) + c1[i] * a) for i in range(3)))
        for yy in range(bot + 1, im.height):
            gd.line([(0, yy), (im.width, yy)], fill=c1)
        im.paste(grad, (0, 0), mask)
    im.save(path, quality=82)


def key_rect(info):
    return tuple(round(v / 4) for v in info['rect'])


def main():
    tr = json.load(open(sys.argv[1], encoding='utf-8'))
    ovr = json.load(open('overrides.json', encoding='utf-8')) if os.path.exists('overrides.json') else {}
    out = sys.argv[2]
    only = set(int(x) for x in sys.argv[3:])
    os.makedirs(out, exist_ok=True)
    report = []
    m = fitz.Matrix(1600 / 1920, 1600 / 1920)
    pages = list(P.all_pages())
    # pasada 1: visibilidad de todas las páginas (sin modificar)
    pre = {}
    for n, d, pg in pages:
        groups = P.group(P.get_lines(pg))
        vi = visibility(d, pg.number, groups)
        infos = [P.para_info(g) for g in groups]
        pre[n] = (groups, vi, infos)
    for n, d, pg in pages:
        if only and n not in only:
            continue
        groups, vi, infos = pre[n]
        skip = set()
        for gi, info in enumerate(infos):
            ink = vi[gi][3]
            best = 0
            for k in range(1, 6):
                pv = pre.get(n - k)
                if not pv:
                    continue
                for gj, inf2 in enumerate(pv[2]):
                    if inf2['es'] == info['es'] and max(abs(a - b) for a, b in zip(inf2['rect'], info['rect'])) < 6:
                        best = max(best, pv[1][gj][3])
            if best and ink < 0.75 * best:
                skip.add(gi)
        seen = set()
        for gi, info in enumerate(infos):
            for k in range(1, 6):
                pv = pre.get(n - k)
                if pv and any(inf2['es'] == info['es'] and max(abs(a - b) for a, b in zip(inf2['rect'], info['rect'])) < 6 for inf2 in pv[2]):
                    seen.add(gi)
                    break
        render_page(pg, tr, report, n, groups, vi, skip, ovr, seen)
        pg.get_pixmap(matrix=m).save(f'{out}/p{n:02d}.jpg', jpg_quality=82)
        draw_raster_title(f'{out}/p{n:02d}.jpg', n)
    json.dump(report, open(os.path.join(out, 'report.json'), 'w'), ensure_ascii=False, indent=0)
    for r in report:
        print(*r)


if __name__ == '__main__':
    main()
