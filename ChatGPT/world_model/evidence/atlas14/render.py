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
from world_model.lp_district_window import rift_window
rift=rift_window(RF/'heights_v16_20260923_v12/authored_floor_outline_native.npy',(0,0,H,B))
fjord=np.load(RF/'fjord_districts_20261002_v1/fjord_districts.npz')['lp']
flags=(flags&3) | (rift[s].astype('uint8')*4) | ((fjord[s]!=0).astype('uint8')*8)
extra=layer()
for bit,label,col in [(1,'Uplifted seabed','#f3a32c'),(2,'High plains','#ad713e'),(4,'Rift seabed','#9c2453'),(8,'Fjord country','#6a57bc')]:
    mask=(flags&bit!=0)&dry[s]
    note(mask,label,ii)
    extra.paste(col+'bc',mask=Image.fromarray(mask))
extra.save(out/'Geology.png')
local=layer()
proposals=defaultdict(dict)
for entry in data('evidence/pc27/current_r1/out/BLOCK_BINDINGS.json')['rows']:
    y,x,k=entry[:3]
    prop=entry[20]
    if prop and prop.startswith('A'):
        proposals[k][prop]=proposals[k].get(prop,0)+1
        box=(48*x,48*y)
        mask=c[s][48*y:48*y+48,48*x:48*x+48]==12
        local.paste({'A1':'#dcac65','A2':'#a4c88e','A4':'#63bba9','A5':'#be91be'}[prop[:2]],box,Image.fromarray(mask))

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
# Geographic annotations in native LP row,column convention
taken=[]
def label(im,at,txt,n,fg=ink,fill='#fffff5',rank=0):
    dr=ImageDraw.Draw(im)
    f=font(n)
    x,y=map(int,at)
    w=math.ceil(f.getlength(txt)/2)+7
    t=n//2+6
    for r in range(0,480,14):
        pts=[(x+round(r*math.cos(q*math.pi/8)),y+round(r*math.sin(q*math.pi/8))) for q in range(16)]
        for u,v in pts:
            if not(w+4<u<b-w-4 and t+4<v<h-t-4):continue
            if any(abs(u-a)<w+c+4 and abs(v-z)<t+d+4 for a,z,c,d in taken):continue
            taken.append((u,v,w,t))
            if r>0:
                dr.line((x,y,u,v),'white',5);dr.line((x,y,u,v),fg,2)
                dr.ellipse((x-4,y-4,x+4,y+4),fg)
            dr.rounded_rectangle((u-w,v-t,u+w,v+t),7,fill,fg,1)
            dr.text((u,v-2),txt,font=f,fill=fg,anchor='mm')
            return
    raise ValueError(txt)
def arrow(dr,pt,direction,col,length=17):
    p=np.array(pt)
    v=np.asarray(direction,dtype=float)
    v=v/max(1,np.linalg.norm(v))*length
    side=np.array([-v[1],v[0]])*.56
    dr.polygon([tuple(p),tuple(p-v+side),tuple(p-v-side)],col)
def pin(j):return names[int(j)] or 'Outside district land'
ledger=read(RF/'basin_routing_20261004_v1/basin_routing_final.json')
def walk(o):
    if isinstance(o,dict):
        if 'sink_y' in o and 'index' in o:yield o
        for v in o.values():yield from walk(v)
    elif isinstance(o,list):
        for v in o:yield from walk(v)
source=(W.parent/'terrain_registry_review_20261125/ROUTING_SOURCES.md').read_text(encoding='utf-8-sig')
receivers={}
for line in source.splitlines():
    if re.match(r'^\| [LP]\d+ \|',line):
        k,did,yx,desc,points=map(str.strip,line.split('|')[1:6])
        if did.isdigit() and k not in receivers:receivers[k]=(int(did),desc,points)
assert len(receivers)==15
for k,j in zip(['P2','P3','P5','P8','P10','P13'],[5693,2075,332,1313,1398,2400]):
    receivers[k]=(j,'Closed' if k=='P2' else 'Rift exemption','No surface outlet required')
labs=np.load(RF/'basin_inventory2_20261004_w1_lp/lp_depression_labels.npz')['labels']
basins=[]
origins=defaultdict(list)
routes=layer()
dr=ImageDraw.Draw(routes)
for k,(did,desc,points) in receivers.items():
    r=next(a for a in walk(ledger) if a['index']==k and str(a.get('basin_id'))==str(did))
    y,x=r['sink_y'],r['sink_x']
    assert labs[y,x]==did
    district=pin(ids[y,x])
    basins.append(dict(basin=k,district=district,y=y,x=x,receiver=desc,evidence=points,author_revision=''))
    origins[district].append(k+' → '+desc)
    xx,yy=x//2,y//2
    col=red if k=='P2' else '#682d80' if desc=='Rift exemption' else '#923d0c'
    dr.ellipse((xx-10,yy-10,xx+10,yy+10),col,'white',3)
    targets=re.findall(r'(\d+),(\d+)',points)
    for ty,tx in targets:
        v=np.array([int(tx)-x,int(ty)-y],float)
        v=v/np.linalg.norm(v)
        start=np.array([xx,yy])
        end=start+v*60
        for col2,width in [('white',9),(col,5)]:dr.line([tuple(start),tuple(end)],col2,width)
        arrow(dr,end,v,col,19)
        taken.append((*tuple(start+v*41),20,20))
    taken.append((xx,yy,11,11))
    label(routes,(xx,yy),k,25,col,'#fff3d7')
table('Basins.csv',basins)
routes.save(out/'Basins.png')
rivers=layer()
dr=ImageDraw.Draw(rivers)
sysdata=data('evidence/ms27/network_r2/out/MEGA_RIVERS.json')
courses=defaultdict(set)
edges=[]
places={}
for e in sysdata['edges']:
    key='R'+e['system_id'][-2:]
    pts=e['native_yx']
    if e['id']=='ink-04-e01':pts=data('evidence/mr27/riftpath_r1/out/RIFT_CORRIDOR.json')['full_edge_native_yx']
    if e['flow']['downstream_node']==e['from_node']:pts=pts[::-1]
    else:assert e['flow']['downstream_node']==e['to_node']
    pts=np.array(pts,float)
    cells=np.concatenate([_segment_cells(u,v)[0] for u,v in zip(pts,pts[1:])])
    crossed=sorted(names[i] for i in np.unique(ids[tuple(cells.T)]) if i)
    for k in crossed:courses[k].add(key)
    edges.append(dict(system=key,edge=e['id'],upstream=e['flow']['upstream_node'],downstream=e['flow']['downstream_node'],district_land=' '.join(crossed),author_revision=''))
    line=pts[:,::-1]/2
    for color,w in [('white',12),(blue,7)]:dr.line(list(map(tuple,line)),color,w,joint='curve')
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
    if dist[-1]>28:
        for s0 in np.linspace(.5,.5,1) if dist[-1]<320 else np.arange(120,dist[-1],240)/dist[-1]:
            i=np.searchsorted(dist,s0*dist[-1])
            arrow(dr,line[i],line[i]-line[i-1],blue,20)
    if key not in places or places[key][0]<dist[-1]:places[key]=(dist[-1],line[len(line)//2])
assert len(places)==7 and len(edges)==19
for k,(_,p0) in places.items():
    taken.append((*p0,9,9))
    label(rivers,p0,k,24,blue,'#e8f8ff')
table('Rivers.csv',edges)
rivers.save(out/'Rivers.png')
water=layer()
caps=data('obligations/CROSSWALK.json')['names']
for k in ['Carrand','Saral','Wuran','Osul']:
    loc=caps[k.upper()]['locator']
    path=R/loc['path']
    if not path.exists():path=W.parents[1]/loc['path']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==loc['sha256']
    with np.load(path) as z:
        mask=np.zeros(loc['shape'],bool)
        mask[z['cell_y'],z['cell_x']]=True
    y,x=np.array(center(mask))+loc['origin_yx']
    label(water,(x/2,y/2),k,25,'#164a66','#d8f4ff')
water.save(out/'Lakes.png')
labels=layer()
districts=[]
for j,sl in enumerate(nd.find_objects(ii),1):
    y,x=center(ii[sl]==j)
    y+=sl[0].start;x+=sl[1].start
    k=names[j];r=led[k];key=r['class'];g=keys[key]
    label(labels,(x,y),k[3:],26,ink,'#fffef0ec')
    districts.append(dict(district=k,code=key,terrain=g['title'],earth=g['examples'],plain_proposals=' / '.join(t+' × '+str(n) for t,n in sorted(proposals[k].items())),local_features=', '.join(dict.fromkeys(notes[k])),rivers=' '.join(sorted(courses[k])),basin_origins=' | '.join(origins[k]),contacts=r['water_contact'],neighbours=r['neighbours'],ledger_km2=r['land_km2'],native_y=int(y)*2,native_x=int(x)*2,author_terrain='',author_earth='',author_drainage=''))
assert len(districts)==105
labels.save(out/'IDs.png')
table('Districts.csv',districts)
save('Review.json',dict(districts=districts,classes=keys,variants=variants,basins=basins,edges=edges))
flat=base.convert('RGBA')
for tile in (bounds,rivers,water,labels,routes):flat.alpha_composite(tile)
flat=flat.convert('RGB')
flat.save(out/'Map.png')
page=Image.new('RGB',(b+1330,h),'#faf8ee')
page.paste(flat)
pen=ImageDraw.Draw(page)
def title(y,t,n=36,color=ink,bold=True):
    while font(n,bold).getlength(t)>1210:n-=1
    pen.text((b+60,y),t,font=font(n,bold),fill=color,anchor='lt')
title(55,'LP    /    AUTHOR REVIEW                                      14 DEC 2026',30,blue)
title(125,'Lishan & Palantine',82)
title(240,'District terrain and major drainage',50)
title(334,'105 DISTRICTS     /     12 TERRAIN CLASSES',33,blue)
for i,(k,g) in enumerate(keys.items()):
    y=409+i*142
    pen.rounded_rectangle((b+60,y,b+162,y+94),9,g['color'])
    pen.text((b+111,y+48),k,font=font(33),fill=ink,anchor='mm')
    pen.text((b+193,y),g['title'],font=font(39),fill=ink,anchor='lt')
    pen.text((b+193,y+52),g['examples'],font=font(33,False),fill=ink,anchor='lt')
title(2120,'READING THE MAP',33,blue)
for i,t in enumerate(['E031  =  LP-E031. Lines follow the district block grid.','Grey land has no district ID. Blue fills show water.','R labels identify required river systems. Blue arrows show flow.','L / P markers locate basin sinks. Short arrows indicate receivers.','Amber arrows give direction only. The course remains open.','Red P2 stays closed. Purple basins have Riftlands exemptions.']):
    title(2190+i*53,t,34,ink,False)
title(2560,'IMMEDIATE RECEIVERS',33,blue)
for i,(left,right) in enumerate(zip(['L1    NW shore','L2    L3 → west shore','L3    West shore','L4    South and west by side','L5    SW sea','L6    L7 → Saral','L7    Saral'],['P1    Eastern lake','P4    North to Carrand','P6    East shore','P7    SE bay','P9    East shore','P11  NE lake','P12  East shore    /    P14  NE shore'])):
    title(2630+i*53,left,34,ink,False)
    pen.text((b+608,2630+i*53),right,font=font(34,False),fill=ink,anchor='lt')
title(3050,'P3, P5, P8, P10 and P13 have no imposed outlet.',34,'#682d80')
title(3160,'SCOPE AND SCALE',33,blue)
for i,t in enumerate(['The map shows district families. Local rulings take precedence.','Earth examples describe landforms. Exact matches remain open.','Use the interactive layers for plains, geology and mountain belts.','The four-lake passage has separate navigation requirements.','Unmarked ground may contain smaller channels or other controls.','Native LP extent   8,192 × 7,572    /    2 native pixels per map pixel','Sources    LP v9 • v17d • R127–128 • D-107 to D-115']):
    title(3230+i*63,t,34,ink,False)
page.save(out/'Plate.png')
page.resize((1550,1082),Image.Resampling.LANCZOS).save(out/'Preview.png')

