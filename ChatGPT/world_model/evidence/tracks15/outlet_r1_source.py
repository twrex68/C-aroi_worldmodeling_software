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
RF=R/'v3_new_world/modeling/intermediates/rf1'
declared.require_inside('lp',[0,0,7572,8192],root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj): (out/p).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf-8')
import traceback
sys.excepthook=lambda a,b,c:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(a,b,c)),encoding='utf8')
import hashlib
from collections import deque
from itertools import groupby
from PIL import Image,ImageDraw,ImageFont
A=D.parent/'atlas14'
B=A/'build_r2/out'
P=D/'plates_r2/out'
hashes={}
for line in (D/'scope-r06.txt').read_text().splitlines()[2:5]:
    name,h=line.split()
    assert hashlib.sha256((D/name).read_bytes()).hexdigest()==h.lower()
    hashes[name]=h
g=read(D.parent/'ms27/network_r2/out/MEGA_RIVERS.json')
edges={e['id']:e for e in g['edges']}
old=np.array(edges.pop('ink-10-e01')['native_yx'])
assert len(edges)==18 and {'ink-06-e01','ink-07-e01'}<=edges.keys()
trace=np.load(D/'lake_r1/out/Trace.npz')
pp=trace['native_yx']
s=trace['source_yx']
contacts=read(D/'lake_r1/out/contacts.json')['observed']
assert len(contacts)==2 and contacts[0]['lake']==4 and contacts[1]['partition_class']==0
start,end=[int(np.argmin(np.linalg.norm(pp-c['point'],axis=1))) for c in contacts]
assert np.allclose(pp[[start,end]],[c['point'] for c in contacts])
ix={tuple(p):i for i,p in enumerate(s)}
prev={start:None}
q=deque([start])
while q:
    i=q.popleft()
    y,x=s[i]
    for j in range(-1,2):
        for k in range(-1,2):
            n=ix.get((y+j,x+k))
            if n is not None and n not in prev:
                prev[n]=i
                q.append(n)
assert len(prev)==len(s)==2713
path=[]
i=end
while i is not None:
    path.append(i)
    i=prev[i]
path.reverse()
seq=[int(t) for t,_ in groupby(trace['district'][path])]
assert set(seq)=={65,24,15,31},seq
tiles=np.unique(np.vstack((old,pp,[c['water'] for c in contacts])).astype(int)//96,axis=0)*96
save('OUTLET.json',dict(ruling='OBL-20261215-LP-R06-OUTLET',system='R06',retired='ink-10-e01',unchanged=list(edges),edge='R06-dec15',flow='E040 lake 4 to sea',district_sequence=seq,observed_pixels=len(prev),contacts=contacts,sha256=hashes,role='Planning guide through observed ink. Native y,x. Shore ties and physical grade pending. Exclude legacy southern channel as a second lake exit.',native_yx=pp[path].tolist(),yxyx_list=[[int(y-16),int(x-16),int(y+112),int(x+112)] for y,x in tiles]))
earlier=Image.open(P/'Earlier.png').convert('RGBA')
mask=Image.new('L',earlier.size)
draw=ImageDraw.Draw(mask)
line=[tuple(p[::-1]/2) for p in old]
draw.line(line,255,25,joint='curve')
for x,y in (line[0],line[-1]):draw.ellipse((x-13,y-13,x+13,y+13),255)
earlier.paste((0,0,0,0),mask=mask)
earlier.save(out/'Earlier.png')
rivers=Image.open(A/'ink_r1/out/Authored.png').convert('RGBA')
draw=ImageDraw.Draw(rivers)
route=[tuple(p[::-1]/2) for p in pp[path]]
draw.line(route,'white',8,joint='curve')
draw.line(route,'#074e91',5,joint='curve')
rivers.save(out/'Rivers.png')
bg=Image.open(B/'Base.png').convert('RGBA')
bg.paste('#eee8d1',mask=Image.fromarray(np.asarray(Image.open(B/'Index.png'))>0))
for layer in [Image.open(B/'Borders.png'),earlier,rivers,Image.open(B/'Lakes.png'),Image.open(B/'Basins.png')]:
    bg.alpha_composite(layer.convert('RGBA'))
bg.save(out/'02-Rivers-map.png')
page=Image.open(P/'02-Rivers.png').convert('RGB')
page.paste(bg,(0,0))
def label(im,x,y,msg,size):
    ImageDraw.Draw(im).text((x,y),msg,font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',size),fill='#193543',stroke_width=2,stroke_fill='white')
w=bg.width
ImageDraw.Draw(page).rectangle((w+30,257,page.width-10,315),'#faf8ed')
label(page,w+45,261,'R06   E040 to sea via E031. Old cyan channel retired.',25)
page.save(out/'02-Rivers.png')
crop=bg.crop((1820,1810,2770,2960))
panel=Image.new('RGB',(950,1300),'#faf8ed')
panel.paste(crop,(0,91))
label(panel,27,9,'R06   /   Lake 4 to the sea',31)
label(panel,27,54,'Deep blue follows the December outlet through E065, E024, E015 and E031.',21)
for x,y,msg in [(170,285,'E040'),(465,335,'E065'),(660,427,'E024'),(550,700,'E015'),(749,1091,'E031'),(58,460,'Retired channel')]:
    label(panel,x,y,msg,19)
for x,y in (route[0],route[-1]):
    x-=1820;y-=1719
    ImageDraw.Draw(panel).ellipse((x-11,y-11,x+11,y+11),outline='#802e59',width=4)
label(panel,25,1258,'Rings mark unsnapped ends. The short cyan channel is inherited from the base.',20)
panel.save(out/'R06.png')
panel.resize((475,650),Image.Resampling.LANCZOS).save(out/'Preview.png')

