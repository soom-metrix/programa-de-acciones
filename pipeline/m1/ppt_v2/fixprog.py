import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
def fix(path):
    im=Image.open(path).convert('RGB'); a=np.array(im).astype(float)
    x0,x1,y0,y1=1212,1335,17,49
    top=a[y0-1,x0:x1]; bot=a[y1+1,x0:x1]
    for y in range(y0,y1+1):
        t=(y-y0)/(y1-y0); a[y,x0:x1]=top*(1-t)+bot*t
    im=Image.fromarray(a.astype('uint8')); d=ImageDraw.Draw(im)
    f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',17)
    d.text((1217,21),'Your progress',font=f,fill=(255,255,255))
    im.save(path)
for p in sys.argv[1:]: fix(p)
