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
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
import math,hashlib
atlas=D.parent/'atlas14'
src=RF/'island_inventory_20261001_v3/inventory.json'
group=read(D.parent/'pc27/current_r1/out/BLOCK_BINDINGS.json')['islands']
allrows=[r for r in read(src)['islands'] if r['sheet']=='lp']
rows=sorted([r for r in allrows if r['area_km2']>30000*2.589988110336],key=lambda r:r['centroid_yx'])
assert len(rows)==22 and len(allrows)==264
classes=np.load(RF/'partition_20260924_v17d_lp/lp_partition.npz')
dry=(classes['cls']>=4)&(classes['lake_id']==0)
native=np.load(RF/'lp_rf1_masks.npz')
hints=[(native[k],c) for k,c in [('foot','#dfc299'),('ranges','#a96a51'),('lone','#754255'),('passes','#fff8ec')]]
ink='#15384b';teal='#00675e';paper='#fcfaf4';ocean='#dcecf2'
def f(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',n)
def text(d,x,y,s,n,c=ink,b=False,anc='lt'):
    d.text((x,y),s,font=f(n,b),fill=c,anchor=anc)
def maskpaint(im,m,col):im.paste(col,(0,0,im.width,im.height),Image.fromarray(m))
locator=Image.new('RGB',(8192,7572),ocean)
maskpaint(locator,dry,'#b9c9be')
tab=[]
for i,r in enumerate(rows):
    z=group[str(r['body'])]
    k=r['gazetteer_id']
    assert k==z['id']
    y,x,v,u=r['bbox_yxyx']
    by=max(0,y-10);bx=max(0,x-10)
    sl=np.s_[by:v+10,bx:u+10]
    lab,n=nd.label(dry[sl],np.ones((3,3)))
    ids=[j for j,bb in enumerate(nd.find_objects(lab),1) if bb==(slice(y-by,v-by),slice(x-bx,u-bx)) and (lab==j).sum()==r['px']]
    assert len(ids)==1,k
    m=lab==ids[0]
    locator.paste(teal,(bx,by),Image.fromarray(m))
    t=m[y-by:v-by,x-bx:u-bx]
    canvas=Image.new('RGB',(u-x,v-y),ocean)
    maskpaint(canvas,t,'#f7f2da')
    maskpaint(canvas,t&~nd.binary_erosion(t),'#446d75')
    a,b=canvas.size
    ratio=min(1030/a,780/b)
    shape=(round(a*ratio),round(b*ratio))
    dw,dh=shape
    dx=(1140-dw)//2;dy=125+(790-dh)//2
    def plate(im):
        p=Image.new('RGB',(1140,940),ocean)
        p.paste(im.resize(shape,Image.Resampling.NEAREST),(dx,dy))
        d=ImageDraw.Draw(p)
        d.rectangle((0,0,1140,112),paper)
        text(d,26,14,k[-3:]+'   '+(r['name'] or 'Unnamed'),38,ink,True)
        text(d,1110,19,f"{r['area_km2']/2.589988110336:,.0f} mi²",31,teal,True,'rt')
        text(d,27,69,(z.get('group') or 'LP')+'   /   '+(z.get('authored_feature') or 'Open for district markup'),24)
        return p
    plain=plate(canvas)
    plain.save(out/(k+'.png'))
    for mask,col in hints:maskpaint(canvas,t&mask[y:v,x:u],col)
    plate(canvas).save(out/(k+'-context.png'))
    tab.append(dict(id=k,name=r['name'] or 'Unnamed',group=z.get('group'),mi2=round(r['area_km2']/2.589988110336,2),km2=r['area_km2'],feature=z.get('authored_feature'),native_bbox=[y,x,v,u],card_xywh=[dx,dy,dw,dh],cells=int(t.sum()),page=1+i//11,slot=i%11+1))
loc=locator.resize((2800,2588),Image.Resampling.LANCZOS)
del locator
d=ImageDraw.Draw(loc)
used=[]
for t in tab:
    y,x,v,u=t['native_bbox']
    ax,ay=(x+u)*1400/8192,(y+v)*1294/7572
    for rad in range(60,500,14):
        for angle in np.arange(0,2*math.pi,.38):
            cx,cy=ax+rad*math.cos(angle),ay+rad*math.sin(angle)
            if not (55<cx<2745 and 40<cy<2548):continue
            if all(abs(cx-q)>101 or abs(cy-w)>62 for q,w in used):break
        else:continue
        break
    used.append((cx,cy));d.line((ax,ay,cx,cy),ink,4)
    d.ellipse((ax-7,ay-7,ax+7,ay+7),'#f6ae48',ink,2)
    d.rounded_rectangle((cx-45,cy-26,cx+45,cy+26),8,paper,ink,2)
    text(d,cx,cy-2,t['id'][-3:],32,ink,True,'mm')
loc.save(out/'Locator.png')
for page in (1,2):
    p=Image.new('RGB',(4700,3090),paper)
    d=ImageDraw.Draw(p)
    text(d,50,28,'Lishan & Palantine    /    Island districts',65,ink,True)
    text(d,4650,38,f'LP     •     {page} / 2',50,teal,True,'rt')
    text(d,53,122,'Over 30,000 mi²    •    North up    •    Islands enlarged independently    •    Draw boundaries and label interiors. Mark fixed features explicitly. Leave undecided areas blank.',34)
    for t in tab:
        if t['page']!=page:continue
        j=t['slot']-1
        p.paste(Image.open(out/(t['id']+'.png')),(40+1160*(j%4),206+960*(j//4)))
    p.paste(loc.resize((992,917),Image.Resampling.LANCZOS),(3600,2130))
    p.save(out/f'Plate-{page}.png')
    p.resize((940,618),Image.Resampling.LANCZOS).save(out/f'preview-{page}.png')
save('Islands.json',tab)
save('checks.json',dict(inventory_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),total=len(allrows),included=len(rows),unique=len(set(t['id'] for t in tab)),largest_excluded=max(r['area_km2'] for r in allrows if r not in rows),min_included=min(r['area_km2'] for r in rows)))
reg=read(W/'obligations/REGISTRY.json')
save('Rulings.json',[r for r in reg['obligations'] if r['status']=='CURRENT' and 'lp' in r['sheets']])

