import fitz, sys, os
src=[('/mnt/user-data/uploads/d98ce604-M1_Acciones_Inchcape_Parte_1.pdf',0),('/mnt/user-data/uploads/c4ea78f3-M1_Acciones_Inchcape_Parte_2.pdf',54)]
outdir=sys.argv[1] if len(sys.argv)>1 else 'es'
srcs=sys.argv[2:] if len(sys.argv)>2 else None
if srcs: src=[(srcs[0],0),(srcs[1],54)]
m=fitz.Matrix(1600/1920,1600/1920)
for f,off in src:
    d=fitz.open(f)
    for i,p in enumerate(d,1):
        p.get_pixmap(matrix=m).save(f'{outdir}/p{off+i:02d}.jpg',jpg_quality=82)
