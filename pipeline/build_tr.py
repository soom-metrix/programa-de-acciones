import json,re
u=[l.rstrip('\n').split('\t',1)[1] for l in open('uniq_paras.txt',encoding='utf-8')]
tr={}
bad=[]
for line in open('tr_src.txt',encoding='utf-8'):
    parts=line.rstrip('\n').split('\t',1); i=int(parts[0]); en=parts[1] if len(parts)>1 else ''
    es=u[i-1]
    en=en.replace('\\n','\n')
    if en=='=': en=es
    # tag check
    te=sorted(re.findall(r'\[/?\d\]',es)); tn=sorted(re.findall(r'\[/?\d\]',en))
    if set(te)!=set(tn): bad.append((i,es[:50],en[:50]))
    tr[es]=en
assert len(tr)==len(u), (len(tr),len(u))
json.dump(tr,open('tr_en.json','w'),ensure_ascii=False,indent=0)
print('ok',len(tr)); [print(b) for b in bad]
