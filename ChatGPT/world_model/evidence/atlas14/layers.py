from PIL import Image,ImageDraw,ImageFont,ImageColor
from scipy import ndimage as nd
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.lp_mega_rivers import _segment_cells
from world_model.lp_ruled_terrain import RuledTerrainPatches,FORM_NAMES
from collections import defaultdict
import math,re,hashlib,base64,io
def table(name,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def data(p):return read(W/p)
def rgb(c):return ImageColor.getrgb(c)
keys={}
for row in """01|916392|Alpine branching massif|High crests, branching spurs and glacial troughs|Glarus Alps, Écrins, Upper Engadine
02|c57969|Collision front and hinterland|Steep outer front, folded ridges and interior valleys|Bauges and Pallars fronts, Glarus interior
05|b3a06a|Rounded dissected uplands|Rounded divides cut by branching valleys|Western Cascades, Napf upland
06|e6a679|Fault-block basins and ranges|Separate tilted ranges and broad basin floors|Ruby–Humboldt, Toiyabe–Dixie
07|bd5370|Rift corridor|Fault scarps and a depressed axial floor|San Luis rift, Upper Rhine graben
08|d4b88f|Plateau and escarpment|Broad tops, sharp margins and incised valleys|Grand Mesa, Flat Tops, Kaiparowits
09|dce3b7|Quiet veined plain|Gently varying divides and integrated river valleys|Nebraska loess, western Kansas • see variants
11|f5d881|Mountain-front piedmont|Fan aprons grading away from the range|Canterbury fans, Guadix glacis
13|83bba4|Lake-rich lowland|Low divides, lake chains and spillways|Wollaston, Voyageurs lowlands
15|829ac1|Fjord coast|Deep troughs, low skerry shores and backlands|Nordfjord, Bohuslän, Hardangervidda
16|66a0a2|Rocky coastal mosaic|Bedrock headlands, coves and island clusters|Blue Hill Bay, Frøya–Hitra
17|aedcce|River mouth or lake margin|Depositional flats, distributaries or strandplains|Atchafalaya mouth, Michigan strandplain""".splitlines():
    code,col,title,form,examples=row.split('|')
    keys['D'+code]=dict(color='#'+col,title=title,form=form,examples=examples)
variants={'Rolling • A1':'Nebraska loess, western Kansas','Lowland • A2':'Illinois till plain, Texas Blackland Prairie','Level interior':'Red River Valley, Manitoba Lake Agassiz','Dry highland • A3':'Llano Estacado, eastern Snake River Plain','Wet coastal • A4':'Albemarle–Pamlico, Texas coastal prairie','Mountain plain • A5':'South Park, Big Hole Valley','Lone ranges / rough country':'Small Arizona, Nevada, Utah and New Mexico chains','Canyon forms':'Bryce, Dinosaur, Grand Canyon and Canyonlands'}
table('Earth-key.csv',[dict(key=k,**v,author_revision='') for k,v in keys.items()]+[dict(key=k,color='',title=k,form='Local comparison only',examples=v,author_revision='') for k,v in variants.items()])
led={r['instance']:r for r in csv.DictReader((W/'obligations/records/out/LEDGER.csv').open(encoding='utf-8-sig'))}
d=RF/'districts_20260920_v9'
dj=read(d/'lp_districts.json')
names=['']+[r['district_instance_id'] for r in dj['instances']]
assert set(names[1:])==set(led) and len(led)==105
p=np.load(RF/'partition_20260924_v17d_lp/lp_partition.npz')
c=p['cls']
dry=c>=4
idx=np.load(d/'lp_districts.npz')['instance'].astype('uint8')
bp=dj['block_px']
H,B=c.shape
ids=np.zeros_like(c)
ids[:idx.shape[0]*bp,:idx.shape[1]*bp]=idx.repeat(bp,0).repeat(bp,1)
ids[~dry]=0
s=np.s_[::2,::2]
ii=ids[s].copy()
h,b=ii.shape
size=(b,h)
colors=np.array([rgb('#e4e1d7')]+[rgb(keys[led[k]['class']]['color']) for k in names[1:]],'uint8')
base=colors[ii]
for j,col in enumerate(['#d6e7ef','#a0cade','#87c9e6','#449dc7']):base[c[s]==j]=rgb(col)
base=Image.fromarray(base)
base.save(out/'Base.png')
Image.fromarray(ii).save(out/'Index.png')
bounds=Image.new('RGBA',size)
a=(nd.maximum_filter(ii,3)!=nd.minimum_filter(ii,3)) & (ii>0)
bounds.paste('#324f59a0',mask=Image.fromarray(a))
bounds.save(out/'Borders.png')
def layer():return Image.new('RGBA',size)
def font(n,bold=True):return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',n)
ink='#143242'
blue='#004c93'
red='#a23426'
def center(m):
    z=nd.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]
    return np.unravel_index(z.argmax(),z.shape)
notes=defaultdict(list)
def note(m,label,ix=ids):
    for j in np.unique(ix[m]):
        if j:notes[names[j]].append(label)
geo=LPGeologyMap.load()
flags=np.zeros_like(ii)
for i in range(0,h,128):
    flags[i:i+128]=geo.sample(*np.mgrid[i*2:min(H,i*2+256):2,0:B:2])
extra=layer()
for bit,label,col in [(1,'Uplifted seabed','#f3a32c'),(2,'High plains','#ad713e'),(4,'Rift seabed','#9c2453'),(8,'Fjord country','#6a57bc')]:
    mask=(flags&bit!=0)&dry[s]
    note(mask,label,ii)
    extra.paste(col+'bc',mask=Image.fromarray(mask))
extra.save(out/'Geology.png')
local=layer()
approved=data('evidence/pa27/accept_r1/out/ACCEPTED.json')['blocks']
table('Plain-blocks.csv',[{k:r[k] for k in ['district','id','bbox_yx','ordinary_cells','excluded_plain_cells','accepted_text','treatment']} for r in approved])
with np.load(W/'evidence/bi27/blocks_r2/out/BLOCK_MASKS.npz') as z:
    m=np.zeros_like(dry)
    for (y,x),mask in zip(z['block_yx'],z['cells']):m[y*96:y*96+96,x*96:x*96+96]=mask==1
    assert m.sum()==1559200
    note(m,'Level interior (D-115)')
    local.paste('#ffffcb',mask=Image.fromarray(m[s]))
for r in data('evidence/pc27/blends_r1/out/BLENDS.json')['blocks']:
    j=idx[r['block_y'],r['block_x']]
    for t in np.flatnonzero(np.any(r['weights'],axis=0)):
        if j:notes[names[j]].append('Blend '+['A1','A2','level','A4','A5','unconfirmed'][t])
    for y,x0,x1 in r['spans']:
        if y%2==0:local.paste('#a4cd45',((x0+1)//2,y//2,(x1+1)//2,y//2+1))
for (y,x),(v,mask) in RuledTerrainPatches(data('evidence/xp27/patches_r1/out/PATCHES.json')).blocks.items():
    j=idx[y,x]
    if j:notes[names[j]].append(FORM_NAMES[str(v)])
    local.paste('#ae5035',(x*48,y*48),Image.fromarray(mask[::2,::2]))
local.save(out/'Local.png')
masks=np.load(RF/'lp_rf1_masks.npz')
structure=layer()
for k,col in [('foot','#995c3244'),('ranges','#703d2cb0'),('lone','#44223ec0'),('passes','#fffbd4')]:
    mask=masks[k]&dry
    note(mask,'RF1 '+k)
    structure.paste(col,mask=Image.fromarray(mask[s]))
structure.save(out/'Structure.png')
reg=data('obligations/REGISTRY.json')['obligations']
res=read(D/'lookup.obligations.json')['results'][0]
hits={r['obligation_id'] for r in res['hits']}
allids=hits|set(res['untested_ids'])
rules=[dict(scope='intersects sheet' if r['obligation_id'] in hits else 'no locator',**{k:r.get(k,'') for k in ['obligation_id','place','decision','status','source_id','carrier','author_verbatim']}) for r in reg if r['obligation_id'] in allids]
table('Rulings.csv',rules)
save('checks.json',dict(keys=len(keys),districts=len(led),unassigned_dry_pixels=int(((ids==0)&dry).sum()),rulings=len(rules)))

