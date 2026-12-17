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
from PIL import Image,ImageDraw,ImageFont,ImageColor
from scipy import ndimage as nd
import math,hashlib
A=D.parent/'atlas14'
B=A/'build_r2/out'
doc=read(B/'Review.json')
I=np.array(Image.open(B/'Index.png'))
RANGES=read(D.parent/'pc27/current_r1/out/BLOCK_BINDINGS.json')['ranges']
rg=np.load(RF/'ranges_20260918_v3/lp_ranges.npz')['range_id'][::2,::2]
base=Image.open(B/'Base.png').convert('RGBA')
w,h=base.size
assert rg.shape==(h,w)
ink='#132f3e';rust='#a23b18';blue='#064687';green='#006549'
def font(n,b=True):return ImageFont.truetype('C:/Windows/Fonts/segoeui'+('b' if b else '')+'.ttf',n)
def text(d,x,y,t,n,col=ink,b=True,limit=1100):
    while font(n,b).getlength(t)>limit:n-=1
    d.text((x,y),t,font=font(n,b),fill=col,anchor='lt')
def lay():return Image.new('RGBA',(w,h))
def add(im,*ls):
    im=im.copy()
    for l in ls:im.alpha_composite(l)
    return im
def tint(im,mask,c):im.paste(c,(0,0,w,h),Image.fromarray(mask))
def tag(layer,x,y,t,c):
    d=ImageDraw.Draw(layer);f=font(29);r=math.ceil(f.getlength(t)/2)+10
    d.rounded_rectangle((x-r,y-23,x+r,y+23),9,'#fffdf5',c,3)
    d.text((x,y-2),t,font=f,anchor='mm',fill=c)
def export(name,im,title,sub,groups):
    im.convert('RGB').save(out/(name+'-map.png'))
    p=Image.new('RGB',(w+1260,h),'#fbf9f1');p.paste(im)
    d=ImageDraw.Draw(p)
    text(d,w+55,65,'LISHAN   /   PALANTINE      •      AUTHOR REVIEW     '+name[:2],32,green)
    text(d,w+55,149,title,73)
    text(d,w+55,268,sub,37,ink,False)
    y=390
    for head,lines in groups:
        d.line((w+55,y-27,w+1195,y-27),'#b1c7bd',3)
        text(d,w+55,y,head,39,green);y+=78
        for line in lines:
            text(d,w+58,y,line,36,ink,False);y+=62
        y+=65
    assert y<h+40,(name,y)
    p.save(out/(name+'.png'))
    p.resize((1071,757),Image.Resampling.LANCZOS).save(out/(name+'-small.png'))
bg=base.copy()
tint(bg,I>0,'#eee8d1')
borders=Image.open(B/'Borders.png')
lakes=Image.open(B/'Lakes.png')
rivers=Image.open(A/'ink_r1/out/Authored.png')
terrain=Image.open(B/'Structure.png')
mt=lay()
records=[]
for z in (10,13):
    RANGES[str(z)]=dict(atlas_id='LP-R'+str(z),type='untyped footprint • review',front_bearing_deg=None)
for key,r in sorted(RANGES.items(),key=lambda p:int(p[0])):
    m=rg==int(key)
    if not m.any():continue
    color=('#a56544' if 'cordillera' in r['type'] else '#955164' if 'himalayan' in r['type'] else '#514278' if 'volcanic' in r['type'] else '#786444')
    tint(mt,m,color+'db')
    y,x=np.where(m);j=np.argmin(((x-x.mean())**2+(y-y.mean())**2))
    records.append(dict(id='M'+key.zfill(2),x=int(x[j]),y=int(y[j]),**r))
for r in records:tag(mt,r['x'],r['y'],r['id'],rust if r['id'] in ('M10','M13') else ink)
mt.save(out/'Ranges.png')
save('range-check.json',dict(records=records,raw_ids=[int(i) for i in np.unique(rg)]))
lines=[r['id']+'    '+r['type']+('   /   front '+str(r['front_bearing_deg'])+'°' if r['front_bearing_deg']!=None else '') for r in records]
export('01-Mountains',add(bg,terrain,mt,lakes),'Mountain systems','Keep a family, change it, or mark different sectors.',[
('Registered families   •   M01 = LP-R01',lines),
('Earth comparisons   /   choose or combine',['A   Cordillera    •    Andes, Rockies','B   Major collision    •    Himalayas, Karakoram, Pamir','C   Alpine    •    Alps, Pyrenees, Carpathians','D   Mature ranges    •    Appalachians, Urals','E   Fault fronts    •    Tetons, Sierra Nevada','F   Volcanic    •    Cascades, Virunga','G   Glacial coasts    •    Coast Mountains, Scandinavia','H   Dissected highlands    •    Ethiopian Highlands','I    Small isolated chains    •    Nevada, Arizona']),
('Useful annotations',['Add a family letter or your own Earth example.','Draw a boundary only where character changes.','Mark a steep face, broad pass or essential valley.','Bearings are clockwise from north. Blank means open.','M06 west follows the existing polarity interpretation.','Earlier proposed families remain available for revision.']),
('Reading the map',['Dark fills follow range masks. Tan shows foothill context.','Small dark patches include isolated mountains.','M10 and M13 are present in the raster only here.','Island annotations remain separate.'])])
old=np.array(Image.open(B/'Rivers.png'))
old[:,:,:3][(old[:,:,0]<80)&(old[:,:,3]>0)]=[184,71,16]
old=Image.fromarray(old);old.save(out/'Earlier.png')
basins=Image.open(B/'Basins.png')
export('02-Rivers',add(bg,borders,old,rivers,lakes,basins),'River priorities','Trace only reaches whose role or location matters.',[
('Source layers',['Blue    •    15 December required river traces','Rust    •    Earlier D-112 systems, including the R04 approach','R numbers identify earlier systems only.','Amber arrows    •    Basin destinations, course open','Purple    •    Rift exemptions      Red    •    P2 closed','Adjacent blue and rust lines may represent one river.','Ink interruptions may be hidden by mountain symbols.']),
('Importance    /    draw along the relevant reach',['S    Exceptional trunk or discharge-ranked super river','M   Major regional trunk','T    Story-critical tributary','All blue rivers remain required, even if left unmarked.']),
('Navigation    /    mark upstream and downstream limits',['C    Cargo route       B    Powered boats       X    Barrier','Add the vessel or seasonal limits only when important.','Mark waterfalls, portages and changes of class.','Keep the Wuran–Osul–Carrand–Saral passage.','The falls to the sea remain a transfer point.']),
('Fixed geography',['J    Essential junction       P    Port or city       F    Fixed crossing','Place the symbol at the required location.','Add a note for any strict bank, approach or location.','Elsewhere, allow local movement within the corridor.']),
('Course differences',['Mark BOTH for separate rivers or SAME for a shared course.','Mark a preferred alignment where a difference matters.','No unmarked branch is deleted.','L4 retains two exits on opposite sides of the valley.','Keep the two northeastern lake outlets in view.'])])
src=Image.open(W/'obligations/records/lp_districts_20261215/partial marking.png').convert('RGB')
assert src.size==(w,h)
s=np.array(src).astype('int16')
red=(s[:,:,0]-s[:,:,1]>90)&(s[:,:,0]-s[:,:,2]>85)&(s[:,:,1]<108)
marks=lay();tint(marks,nd.maximum_filter(red,2),'#bb261e');marks.save(out/'Markup.png')
proposals=[
('A',369,584,'NW coastal plain','Low coastal plain with rocky points at fjord margins'),
('B',915,505,'NW inland belt','Rolling uplands, hill clusters toward fjord heads'),
('C',1149,507,'North of the high plains','Highlands descending into glacial coastal valleys'),
('D',2207,748,'Unfinished L','Lowland plain with valleys feeding the inland lake'),
('E',2452,478,'North of the open boundary','Rolling hills and lake hollows near the fjord belt'),
('F',2918,843,'Eastern low coast','Low coastal plains with local bedrock headlands'),
('G',600,1139,'Western mountain apron','Dissected piedmont grading into coastal lowlands'),
('H',1305,1120,'Western Carrand hinterland','High plains with terraces and lakeward tributaries'),
('I',2920,1515,'Eastern headland','Rolling coastal plain, locally rocky on exposed edges'),
('J',550,1990,'SW peninsula','Low rolling interfluves with broad river valleys'),
('K',1533,2144,'Southern mountain margin','Foothills and fans stepping down to coastal plains'),
('L',1300,2810,'Far southern peninsula','Rolling lowlands with inherited hill clusters')]
pins=lay()
for k,x,y,area,idea in proposals:
    assert I[round(y*h/3071),round(x*w/3323)]>0,k
    tag(pins,round(x*w/3323),round(y*h/3071),'?'+k,green)
pins.save(out/'Pins.png')
save('proposals.json',[dict(id=k,x=round(x*w/3323),y=round(y*h/3071),area=a,proposal=t,district=int(I[round(y*h/3071),round(x*w/3323)])) for k,x,y,a,t in proposals])
export('03-Mainland',add(base,marks,lakes,pins),'Mainland proposals','Red preserves your partial markup. Green marks questions.',[
('Regional suggestions   /   A–F',[v for k,x,y,a,t in proposals[:6] for v in [k+'    '+a,'       '+t]]),
('Regional suggestions   /   G–L',[v for k,x,y,a,t in proposals[6:] for v in [k+'    '+a,'       '+t]]),
('How to mark',['Accept, revise or leave each question open.','Pins indicate areas to discuss. No polygons are assigned.','Earlier district colours remain beneath the markings.','Retain existing contacts unless redrawn.','D keeps the unfinished northern L open for confirmation.','Mark the three descending sides of the SE elevated plain.','Mark special coasts only. Other coasts inherit local context.','Island guidance is maintained separately.'])])
save('rulings.json',[r for r in read(W/'obligations/REGISTRY.json')['obligations'] if r['status']=='CURRENT' and 'lp' in r['sheets']])

