"""Geography and label placement shared by the numerical map preflight and its single render."""
from collections import Counter
from functools import lru_cache
import argparse
import math
import os
from pathlib import Path

import numpy as np
from PIL import ImageFont
from scipy import ndimage

from world_model.lp_district_window import INPUTS, RIFT_BOX
from world_model.lp_terrain_bindings import LPGeologyMap
from map_inputs import BOX, HERE, ROOT, digest, gated, read

W, H = 1440, 1331
BP = 96
COLS, ROWS = 8192, 7572
NAMES = ['Carrand','Wuran','Osul','Saral']
PLAIN = {
    'A1 rolling': ('Rolling plain', '#98bd89'),
    'A2 lowland': ('Lowland plain', '#69a49e'),
    'A4 wet coastal': ('Wet coastal plain', '#658fc6'),
    'A5 mountain plain': ('Mountain plain', '#bca78b'),
    'level interior': ('Level interior', '#d7d18c'),
    'steeper than the A1 bank (no category)': ('Above rolling reference slope', '#e6bad1')
}
STEEP = 'steeper than the A1 bank (no category)'
INK='#20312f'
PAPER='#fcfaf4'
OCEAN='#e0eded'
LAND='#edeadb'
YELLOW='#fae99f'
ORANGE='#edbd91'
FJORD='#b84b49'
GOLD='#ac8736'
OPEN='#6c2873'
SLOPE='#994163'
SIZE=(3100,2180)


@lru_cache(maxsize=60)
def font(size,kind='regular'):
    name={'regular':'segoeui','bold':'segoeuib','serif':'georgia','italic':'georgiai','mono':'consola'}[kind]
    return ImageFont.truetype(str(Path('C:/Windows/Fonts')/(name+'.ttf')),size)


def screen(y,x):
    return [int((x+.5)*W/COLS),int((y+.5)*H/ROWS)]


def block_center(row):
    return screen((row['block_y']+.5)*BP-.5,(row['block_x']+.5)*BP-.5)


def block_rect(r):
    y,x=r['block_y']*BP,r['block_x']*BP
    return [int(x*W/COLS),int(y*H/ROWS),min(W-1,int((x+BP)*W/COLS)-1),min(H-1,int((y+BP)*H/ROWS)-1)]


def make_grids(rows):
    shape=(math.ceil(ROWS/BP),math.ceil(COLS/BP))
    owner=np.zeros(shape,np.int16)
    proposal=np.zeros(shape,np.uint8)
    for r in rows:
        y,x=r['block_y'],r['block_x']
        if r['instance']:
            owner[y,x]=int(r['instance'].removeprefix('LP-E'))
        desc=r['plain_proposal']
        if desc:
            proposal[y,x]=list(PLAIN).index(desc)+1
    if len(set(owner.ravel())-{0})!=105:
        raise ValueError('District boundaries omit a registered instance')
    return owner,proposal


def source_layers(doc,data,ys,xs):
    actual={}
    def verified(key,local=False):
        path=(ROOT if local else data)/key
        identity=doc['source_sha256'][key]
        if digest(path)!=identity:
            raise ValueError('Map source differs from block table: '+key)
        actual[key]=identity
        return path
    with np.load(verified(INPUTS['partition'][0]),allow_pickle=False) as z:
        fields={k:z[k][np.ix_(ys,xs)] for k in ('cls','lake_id','land_final')}
    with np.load(verified(INPUTS['fjord_district'][0]),allow_pickle=False) as z:
        fjord=z['lp'][np.ix_(ys,xs)].astype(bool)
    top,left,bottom,right=RIFT_BOX
    packed=np.load(verified(INPUTS['rift_floor'][0]),allow_pickle=False)
    floor=np.unpackbits(packed,count=(bottom-top)*(right-left)).reshape(bottom-top,right-left)
    fy=(ys>=top)&(ys<bottom)
    fx=(xs>=left)&(xs<right)
    rift=np.zeros((len(ys),len(xs)),bool)
    rift[np.ix_(fy,fx)]=floor[np.ix_(ys[fy]-top,xs[fx]-left)]
    cross=read(verified('ChatGPT/world_model/obligations/CROSSWALK.json',True))['names']
    anchors={}
    for name in NAMES:
        loc=cross[name.upper()]['locator']
        oy,ox=loc['origin_yx']
        with np.load(verified(loc['path']),allow_pickle=False) as z:
            yy=z['cell_y'].astype(np.int32)+oy
            xx=z['cell_x'].astype(np.int32)+ox
        # Choose an actual bed cell nearest the cell centroid, even on a narrow or curved lake.
        pos=np.argmin((yy-yy.mean())**2+(xx-xx.mean())**2)
        anchors[name]=[int(yy[pos]),int(xx[pos])]
    atlas=LPGeologyMap.load()
    for key in ('source_masks.json','author_map.png','registration.json'):
        if doc['map_provenance'][key]!=atlas.provenance[key]:
            raise ValueError('D-107 registration changed after the table build')
    land=(fields['cls']>=4)&(fields['lake_id']==0)
    binding=atlas.bind(ys[:,None],xs[None,:],land=land,rift_floor=rift,fjord_district=fjord)
    return fields,land,binding,anchors,actual


def separated(a,b):
    return a[2]+2<b[0] or b[2]+2<a[0] or a[3]+2<b[1] or b[3]+2<a[1]


def place(labels):
    placed=[]
    for text,anchor,dx,dy,size,kind in labels:
        face=font(size,'italic' if kind=='water' else ('mono' if kind in ('open','steep') else 'bold'))
        length=math.ceil(face.getlength(text))
        # Keep true anchors visible: for tight clusters prefer a free neighboring label with a leader.
        offsets=[(dx,dy)]
        for r in (18,30,44,62,83,106,136,160):
            offsets += [(round(r*math.cos(t*math.pi/8)),round(r*math.sin(t*math.pi/8))) for t in range(16)]
        for ox,oy in offsets:
            x,y=anchor[0]+ox,anchor[1]+oy
            rect=(x-length/2-3,y-size/2-3,x+length/2+3,y+size/2+3)
            if (rect[0]>=4 and rect[1]>=4 and rect[2]<W-4 and rect[3]<H-4
                    and all(separated(rect,b['rect']) for b in placed)):
                placed.append(dict(text=text,anchor=anchor,xy=[x,y],rect=rect,size=size,kind=kind))
                break
        else:
            raise ValueError('Map label cannot be fitted: '+text)
    return placed


def scene():
    p,doc,rows=gated(Path(os.environ['CEAROI_ROOT']))
    ys=np.floor((np.arange(H)+.5)*ROWS/H).astype(int)
    xs=np.floor((np.arange(W)+.5)*COLS/W).astype(int)
    fields,land,binding,water,actual=source_layers(doc,Path(os.environ['CEAROI_ROOT']),ys,xs)
    owners,proposals=make_grids(rows)
    owner=owners[np.ix_(ys//BP,xs//BP)]
    candidate=proposals[np.ix_(ys//BP,xs//BP)]
    edge=np.zeros_like(land)
    edge[1:]|=owner[1:]!=owner[:-1]
    edge[:,1:]|=owner[:,1:]!=owner[:,:-1]
    source=np.where(land,binding['source_bits'],0)
    if set(np.unique(source))!={0,1,2,4,8,9} or np.any(binding['bound_bits'][~land]):
        raise ValueError('A map layer or northern overlap would be missing')
    # Wide E021 and the two named shores have carefully displaced, true feature anchors.
    left=[]
    offsets={'Carrand':(48,0),'Wuran':(-78,33),'Osul':(62,-40),'Saral':(-41,-34)}
    for name,(dx,dy) in offsets.items():
        left.append((name,screen(*water[name]),dx,dy,22,'water'))
    left.append(('Riftlands',screen(2867,5303),10,0,19,'terrain'))
    joint=np.argwhere((source==9)&land)
    y,x=joint[np.argmin(((joint-joint.mean(axis=0))**2).sum(axis=1))]
    left.append(('Fjord over raised bed',[int(x),int(y)],-18,-97,18,'terrain'))
    for iid in (21,8,24):
        mask=(owner==iid)&land
        yy,xx=np.nonzero(mask)
        pos=np.argmin((yy-yy.mean())**2+(xx-xx.mean())**2)
        left.append((f'LP-E{iid:03d}',[int(xx[pos]),int(yy[pos])],-15,30,18,'district'))
    residual=sorted((r for r in doc['residual_high_plain_blocks'] if r['unresolved_cells']),
                    key=lambda r:(r['block_y'],r['block_x']))
    steeper=[r for r in rows if r['plain_proposal']==STEEP]
    right=[]
    for kind,group in (('open',residual),('steep',steeper)):
        for r in group:
            right.append((f"{r['block_y']}/{r['block_x']}",block_center(r),12,-14,15,kind))
    counts=dict(Counter(r['plain_proposal'] for r in rows if r['plain_proposal']))
    info=dict(table_sha256=p['table_digest_in_check'],named_lake_anchors_yx=water,cartography_sources=actual,
              instances=len(set(owner.ravel())-{0}),owned_blocks=doc['totals']['owned_blocks'],
              plain_proposal_counts=counts,residual_blocks=residual,above_reference_blocks=[
              [r['instance'],r['block_y'],r['block_x']] for r in steeper],
              left_labels=place(left),right_labels=place(right),screen_size_wh=[W,H],plate_size_wh=SIZE,
              geology_display='D-107 author artwork on native dry land. Stipple shows detailed outline disagreement.',
              held_native_cells=sum(n for k,n in doc['totals']['held_cells_by_bits'].items() if int(k)),
              gray_ownerless_blocks=doc['totals']['ownerless']['blocks'])
    return info,dict(fields=fields,land=land,source=source,held=binding['held_bits']!=0,
                     owners=owner,edges=edge,candidates=candidate,ys=ys,xs=xs)


def arguments():
    parser=argparse.ArgumentParser()
    for arg in ('root','out','work'):
        parser.add_argument('--'+arg,required=True,type=Path)
    return parser.parse_args()
