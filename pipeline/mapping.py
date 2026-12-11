import fitz, re, json
from pptx import Presentation
def toks(t): return set(w for w in re.findall(r'[a-záéíóúñü0-9%]+',t.lower()) if len(w)>2 and w not in ('lorem','ipsum','dolor','sit','amet','consectetuer','adipiscing','elit','sed','diam','nonummy','nibh','euismod','tincidunt','laoreet','dolore','magna','aliquam','erat','progreso'))
pdfs=[]
for part,f in ((1,'/mnt/user-data/uploads/d98ce604-M1_Acciones_Inchcape_Parte_1.pdf'),(2,'/mnt/user-data/uploads/c4ea78f3-M1_Acciones_Inchcape_Parte_2.pdf')):
    for i,p in enumerate(fitz.open(f),1): pdfs.append((part,i,toks(p.get_text().replace('ﬁ','fi'))))
pr=Presentation('/mnt/user-data/uploads/01__DI_Acciones_Inchcape_PSP.pptx')
sl=[]
for i,s in enumerate(pr.slides,1):
    t=' '.join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)
    # include group shapes text
    def walk(shs):
        out=''
        for sh in shs:
            if sh.shape_type==6: out+=' '+walk(sh.shapes)
            elif sh.has_text_frame: out+=' '+sh.text_frame.text
        return out
    t=walk(s.shapes)
    sl.append(toks(t))
def sim(a,b):
    if not a and not b: return 0.5
    if not a or not b: return 0
    return len(a&b)/len(a|b)
# DP monotonic alignment: each pdf page -> slide index, non-decreasing strictly increasing
P=len(pdfs); S=len(sl)
import math
NEG=-1e9
dp=[[NEG]*(S+1) for _ in range(P+1)]; bk=[[None]*(S+1) for _ in range(P+1)]
for j in range(S+1): dp[0][j]=0
for i in range(1,P+1):
    for j in range(1,S+1):
        best=NEG;arg=None
        # page i maps to slide j; previous page maps to slide < j
        for k in range(max(0,j-4),j):
            if dp[i-1][k]>best: best=dp[i-1][k];arg=k
        if i==1: best=0;arg=0
        dp[i][j]=best+sim(pdfs[i-1][2],sl[j-1]); bk[i][j]=arg
j=max(range(S+1),key=lambda j:dp[P][j]); m=[]
for i in range(P,0,-1):
    m.append(j); j=bk[i][j]
m=m[::-1]
res=[]
for (part,pg,t),j in zip(pdfs,m):
    res.append({'part':part,'page':pg,'slide':j,'sim':round(sim(t,sl[j-1]),2)})
json.dump(res,open('map.json','w'),indent=0)
for r in res: print(r)
print('unmapped slides', sorted(set(range(1,S+1))-set(m)))
