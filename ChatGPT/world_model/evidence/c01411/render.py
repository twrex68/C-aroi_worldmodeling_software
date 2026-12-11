from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;out=Path(sys.argv[1])
sys.path.insert(0,str(D.parent.parent/'loop/canyon_references'))
from measure import paint
with np.load(out/'SURFACES.npz') as f: a,b=f['baseline'],f['candidate']
parent=Image.open(D.parent/'c01111/candidate_r1/out/CANDIDATE-FULL-50m.png').convert('RGB')
np.testing.assert_array_equal(np.asarray(parent),np.asarray(paint(a[::-1])))
cand=paint(b[::-1]);cand.save(out/'CANDIDATE-FULL-50m.png')
canvas=Image.new('RGB',(1340,1040),'#f2f0ea');dr=ImageDraw.Draw(canvas)
font=lambda n:ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',n)
for x,im,label in [(16,parent,'Parent  C-011'),(682,cand,'Candidate  C-014')]:
    dr.text((x,14),label,font=font(25),fill='#172422');dr.text((x,48),'108,000 years   ·   50 m per pixel',font=font(17),fill='#32493b');canvas.paste(im,(x,80))
dr.text((24,746),'Registered rim-to-river section',font=font(23),fill='#172422')
dr.text((24,782),'Both profiles coincide along the protected section. Dots show C-014 over the C-011 line.',font=font(17),fill='#32493b')
old=a[515-64:561-64,384-64][::-1];new=b[515-64:561-64,384-64][::-1]; vmin=min(old.min(),new.min()); span=max(old.max(),new.max())-vmin
coords=lambda v:[(int(85+i*1150/(len(v)-1)),int(967-130*(h-vmin)/span)) for i,h in enumerate(v)]
dr.line(coords(old),fill='#314c69',width=5)
for x,y in coords(new):dr.ellipse((x-2,y-2,x+2,y+2),fill='#dba44e')
dr.text((24,819),f'{vmin+span:.0f} m',font=font(14),fill='black');dr.text((24,950),f'{vmin:.0f} m',font=font(14),fill='black')
dr.text((70,983),'Rim · 0 m',font=font(15),fill='black');dr.text((1110,983),'River · 2,250 m',font=font(15),fill='black')
canvas.save(out/'COMPARISON.png')





