"""Turns the phoenix from my portfolio site into ASCII art (assets/phoenix.txt).
Run once by hand: python3 scripts/make_phoenix_ascii.py (needs Pillow). The build reads the text file."""
import re
from PIL import Image, ImageDraw
S=10
paths=[("M44 44 C 30 46, 16 56, 2 70 C 18 62, 30 58, 46 50 Z",200),
("M44 46 C 30 54, 22 66, 14 78 C 28 68, 36 60, 48 52 Z",170),
("M46 42 C 32 40, 18 44, 4 52 C 20 50, 32 48, 46 47 Z",140),
("M62 40 C 56 24, 44 10, 30 4 C 40 16, 44 26, 46 36 Z",120),
("M42 46 C 50 36, 70 32, 84 36 C 92 38, 94 44, 88 48 C 76 54, 56 54, 42 46 Z",255),
("M90 29 C 92 20, 98 16, 104 14 C 100 20, 98 24, 97 30 Z",220),
("M99 34 L 112 37 L 99 40 Z",255),
("M64 40 C 60 22, 50 6, 36 0 C 44 14, 46 26, 48 38 C 52 34, 58 36, 64 40 Z",235)]
def poly(d):
    t=re.findall(r'[MCLZ]|-?\d+\.?\d*',d); i=0; pts=[]; cur=None
    while i<len(t):
        c=t[i]; i+=1
        if c=='M': cur=(float(t[i]),float(t[i+1])); i+=2; pts.append(cur)
        elif c=='L': cur=(float(t[i]),float(t[i+1])); i+=2; pts.append(cur)
        elif c=='C':
            p1=(float(t[i]),float(t[i+1])); p2=(float(t[i+2]),float(t[i+3])); p3=(float(t[i+4]),float(t[i+5])); i+=6
            for k in range(1,25):
                u=k/24; a=(1-u)**3; b=3*(1-u)**2*u; cc=3*(1-u)*u*u; dd=u**3
                pts.append((a*cur[0]+b*p1[0]+cc*p2[0]+dd*p3[0], a*cur[1]+b*p1[1]+cc*p2[1]+dd*p3[1]))
            cur=p3
    return [(x*S,y*S) for x,y in pts]
im=Image.new('L',(120*S,80*S),0); d=ImageDraw.Draw(im)
for p,v in paths: d.polygon(poly(p),fill=v)
d.ellipse(((92-8)*S,(36-8)*S,(92+8)*S,(36+8)*S),fill=255)
d.ellipse(((94-1.6)*S,(34.5-1.6)*S,(94+1.6)*S,(34.5+1.6)*S),fill=0)
im=im.crop((0,0,114*S,80*S))
W=64; H=round(W*im.height/im.width*0.5)
sm=im.resize((W,H),Image.LANCZOS)
ramp=" .:-=+*#%@"
rows=[''.join(ramp[min(9,sm.getpixel((x,y))*10//256)] for x in range(W)).rstrip() for y in range(H)]
open('assets/phoenix.txt','w').write('\n'.join(rows)+'\n')
print('\n'.join(rows))
