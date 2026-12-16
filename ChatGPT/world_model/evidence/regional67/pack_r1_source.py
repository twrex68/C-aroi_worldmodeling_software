from pathlib import Path
import argparse,os,sys,json,csv
import numpy as np
from world_model.obligations import declared
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path)
args=ap.parse_args()
out=args.out
out.mkdir()
D=Path(__file__).resolve().parent
W=D.parents[1]
R=Path(os.environ['CEAROI_ROOT'])
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')

import hashlib


from PIL import Image,ImageDraw
from scipy import ndimage as nd
from world_model.loop.review_batch import generate
# Recover the two plotted series of the archived longitudinal section.
# Retain original chart coordinates and remove captions from both.
chart=np.asarray(Image.open(D.parent/'s812/plate_r2/out/COMPARISON.png').convert('RGB'))[1010:1360,155:1822]
def curve(colour):
    labels,n=nd.label((chart==colour).all(axis=-1),np.ones((3,3)))
    return labels==1+np.argmax(np.bincount(labels.ravel())[1:])
base=curve([6,127,128]);extension=curve([179,82,34])
assert base.sum()>2500 and extension.sum()>600
for index,mask in enumerate([base,base|extension]):
    target=Image.new('RGB',(1720,415),'#f6f4ee')
    draw=ImageDraw.Draw(target)
    for i in range(5):
        y=15+83*i
        draw.line((45,y,1712,y),fill='#bccdcb')
        draw.text((1,y-6),str(i*1000),fill='#153745')
    for i in range(0,1401,200):draw.text((40+i*1.19,362),str(i),fill='#153745')
    draw.text((45,392),'Distance from sill (km)     /     Depth (m)',fill='#153745')
    target.paste('#067f80',(45,5,1712,355),Image.fromarray(mask))
    target.resize((860,208),Image.Resampling.LANCZOS).save(out/f'plot{index}.png')
for role in ('visual','goal'):
    generate('C-018',role,out/'plot0.png',out/'plot1.png',out/role,out/(role+'.json'))
