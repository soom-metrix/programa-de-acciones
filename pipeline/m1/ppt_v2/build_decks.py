import copy, sys
from pptx import Presentation
from pptx.util import Emu
from lxml import etree
SRC='/tmp/diff/pdf/new.pptx'
SITE='/home/claude/programa-de-acciones/img/m1'
OVER=[13,27,28,30,31,32,36,51]
A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'

# EN texts: per slide, list of (spanish paragraph text -> english paragraph text)
EN={
 13:{"Del cumplimiento de las métricas de desempeño de la compañía, según el año de otorgamiento del premio.":
     "Meeting the company's performance metrics that apply to the year the award was granted."},
 27:{"Antes de 2026 - 40%":"RUNS","Desde 2026 - 20%":"RUNS"},
 28:{"Antes de 2026 - 40%":"RUNS","Desde 2026 - 20%":"RUNS"},
 30:{"Desde 2026":"From 2026"},31:{"Desde 2026":"From 2026"},32:{"Desde 2026":"From 2026"},
 36:{"¡Muy bien! Ya conoces las métricas que se utilizan para evaluar el desempeño de Inchcape en el PSP.":
     "Well done! You now know the metrics used to assess Inchcape's performance in the PSP.",
     "Recuerda que su aplicación depende del año en que te fue otorgado.":
     "Remember that which ones apply depends on the year your award was granted."},
 51:{"Comienza la evaluación del desempeño de Inchcape según las métricas aplicables al año de otorgamiento del premio PSP.":
     "Inchcape's performance begins to be assessed against the metrics that apply to the year the PSP award was granted."},
}
COMMON={
 "Nivel 1: Conoce tu programa":"Level 1: Know your plan",
 "Métricas de desempeño":"Performance metrics",
 "Las métricas que se evalúan durante los 3 años dependen del año de otorgamiento de tu premio.":"The metrics assessed over the 3 years depend on the year your award was granted.",
 "Antes de 2026":"Before 2026","Desde 2026":"From 2026",
 "Consulta en EquatePlus las condiciones específicas de tu otorgamiento.":"Check the specific terms of your award in EquatePlus.",
 "Beneficio por Acción":"Earnings per Share","Retorno sobre el Capital Empleado":"Return on Capital Employed",
 "Retorno Total al Accionista":"Total Shareholder Return","Flujo de Caja Libre":"Free Cash Flow",
 "Mide cuánto beneficio genera Inchcape por cada acción.":"Measures how much profit Inchcape generates for each share.",
 "Mide con qué eficiencia el negocio genera beneficio a partir del capital invertido.":"Measures how efficiently the business generates profit from the capital invested.",
 "Mide el retorno entregado a los accionistas en relación con empresas comparables.":"Measures the return delivered to shareholders compared with peer companies.",
 "Mide cuánto efectivo real genera el negocio.":"Measures how much real cash the business generates.",
 "EPS":"EPS","ROCE":"ROCE","TSR":"TSR","FCF":"FCF",
}
EN[21]=COMMON; EN[22]=COMMON

def ptext(p): return ''.join(t.text or '' for t in p.iter(A+'t'))
def set_para(p, val):
    runs=p.findall(A+'r')
    if isinstance(val,str): val=[val]
    # assign val pieces to first len(val) runs (keeps formatting of each run); rest emptied
    for i,r in enumerate(runs):
        t=r.find(A+'t'); t.text = val[i] if i<len(val) else ''
    if len(val)>len(runs): runs[-1].find(A+'t').text += ''.join(val[len(runs):])

def translate(slide, table, missing):
    done=set()
    for p in slide._element.iter(A+'p'):
        s=ptext(p).strip()
        if not s: continue
        if s in table:
            v=table[s]
            if v=="RUNS":
                for t in p.iter(A+'t'):
                    t.text=(t.text or '').replace('Antes de 2026','Before 2026').replace('Desde 2026','From 2026')
            else: set_para(p,v)
            done.add(s)
        elif not s.startswith(('Programación','Los slides','Al seleccionar','Al confirmar','Al terminar','Tarjetas','Parpadea','Todos los','DG:')) and table is not COMMON:
            pass
        elif table is COMMON and s not in table and not s.startswith(('Programación','Los slides','Al seleccionar')):
            missing.append(s)
    return done

def fullsize(sh,W,H): return sh.shape_type==13 and sh.width>W*0.99 and sh.height>H*0.98

def build(lang,out):
    prs=Presentation(SRC); W,H=prs.slide_width,prs.slide_height; missing=[]
    for n in OVER:
        s=prs.slides[n-1]
        img=f'{SITE}/{lang}/s{n:02d}.jpg' if False else f'{SITE}/{lang}/s{n}.jpg'
        for sh in s.shapes:
            if fullsize(sh,W,H):
                part,rid=s.part.get_or_add_image_part(img)
                blip=sh._element.find('.//'+A+'blip'); blip.set(R+'embed',rid)
                src=sh._element.find('.//'+A+'srcRect')
                if src is not None: src.getparent().remove(src)
                sh.left,sh.top,sh.width,sh.height=0,0,W,H
    if lang=='en':
        for n,t in EN.items():
            d=translate(prs.slides[n-1],t,missing)
            if t is not COMMON:
                lost=set(t)-d
                if lost: print('NOT FOUND',n,lost)
    if missing: print('untranslated:',sorted(set(missing)))
    prs.save(out)
build('es','/tmp/upd/es.pptx'); build('en','/tmp/upd/en.pptx')
