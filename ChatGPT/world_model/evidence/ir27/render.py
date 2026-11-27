"""Render one released sheet for the eight individually measured LP plain patches."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import traceback

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFont

import cearoi_metric_v1 as metric
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS
from world_model.obligations import declared


HERE=Path(__file__).resolve().parent
BOX=[0,0,7572,8192]
LOC=HERE/'locations_r1/out'
SCREEN=HERE.parent/'pc27/steep_r1/out/STEEP_REVIEW.json'
TRANSFORM='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
TR_SHA='c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'
LOC_SHA='6ab9a55e5bbde45ca631eb3a93eefd85aed7b70bab47a04844673bf8d38b771e'
PAPER,INK,MUTED,RULE='#fbf9f2','#243731','#4a615b','#b0beb2'
GAP,BORDER,MAP=64,62,576
TOP,ROW=186,746
WIDTH=2*BORDER+3*MAP+2*GAP
COLORS={
    0:('Water','#c5e1e5'),1:('Other land','#e9e4d5'),2:('Mapped valley','#a89574'),
    3:('Range, peak or hill','#918c81'),4:('Other plain','#e4d7b9'),
    5:('Rolling plain proposal','#9abf91'),6:('Lowland plain proposal','#69a99c'),
    7:('Level interior proposal','#d8d198'),8:('Wet coastal proposal','#7598bd'),
    9:('Mountain plain proposal','#c0aa94'),10:('Confirmed plain blend','#9ead6c'),
    11:('Other screened steep plain','#ddb7c9'),12:('Ruled rough country','#8f9ca5'),
    13:('Mapped range','#6f7d77'),14:('Uplifted sea bed','#f3d781'),
    15:('Surrounding high plains','#deab77'),16:('Detailed rift floor','#d4b558'),
    17:('Detailed fjord district','#d29783'),18:('Lake country or raised plain','#b6bdcf'),
    19:('Island terrain','#bab894'),20:('Ground for this decision','#962867'),
    21:('Mapped pass','#e6bd8e'),22:('Pass corridor','#d6c7a2'),
    23:('Range terrain','#73716c'),24:('Isolated peak','#9c8e80'),25:('Hills','#c5b698')}


def read(p):
    return json.loads(p.read_bytes().decode('utf-8-sig'))


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


@lru_cache(maxsize=None)
def font(size,style):
    name={'body':'segoeui','bold':'segoeuib','title':'georgia','mono':'consola'}[style]
    return ImageFont.truetype(str(Path('C:/Windows/Fonts')/(name+'.ttf')),size)


def label(pen,xy,words,size=23,style='body',color=INK,anchor='lt'):
    face=font(size,style)
    pen.text(xy,words,font=face,fill=color,anchor=anchor)
    pen.layout_boxes.append((words,list(pen.textbbox(xy,words,font=face,anchor=anchor))))


def geometry(tr):
    if tr.reflect or tr.t['rotation_deg'] != 0:
        raise ValueError('Expected north-up LP native registration')
    north,west=map(float,tr.latlon(-.5,-.5))
    south,east=map(float,tr.latlon(BOX[2]-.5,BOX[3]-.5))
    if not (north>south and east>west):
        raise ValueError('Native registration axis direction changed')
    return [north,west,south,east]


def loc_text(lat,lon):
    def angle(value,pos,neg):
        return f'{abs(value):.2f}°{pos if value>=0 else neg}'
    return angle(lat,'N','S')+'   '+angle(lon,'E','W')


def straddling_edges(codes,mask):
    totals=Counter()
    for a,b in ((np.s_[1:,:],np.s_[:-1,:]),(np.s_[:-1,:],np.s_[1:,:]),
                (np.s_[:,1:],np.s_[:,:-1]),(np.s_[:,:-1],np.s_[:,1:])):
        values,counts=np.unique(codes[b][mask[a]&~mask[b]],return_counts=True)
        totals.update(dict(zip(map(int,values),map(int,counts))))
    return totals


def patch_inputs(tr,doc,screened):
    expected=sorted((r for r in screened['blocks'] if r['remaining_plain_cells']),
                    key=lambda r:(r['block_y'],r['block_x']))
    if len(expected)!=8 or len(doc['locations'])!=8:
        raise ValueError('Eight individually measured blocks are required')
    colors=np.array([ImageColor.getrgb(COLORS[i][1]) for i in range(len(COLORS))],dtype=np.uint8)
    patches=[]
    for number,(loc,ref) in enumerate(zip(doc['locations'],expected),1):
        by,bx=ref['block_y'],ref['block_x']
        if loc['block']!=[by,bx] or loc['instance']!=ref['instance'] or loc['cells']!=ref['remaining_plain_cells']:
            raise ValueError('A location no longer matches its reviewed district, address or count')
        file=LOC/loc['file']
        if file.parent.resolve()!=LOC.resolve() or digest(file)!=loc['file_sha256']:
            raise ValueError('Location crop differs from the measured packet')
        with np.load(file,allow_pickle=False) as z:
            core,remaining,context=z['core'],z['remaining'],z['context']
            partition=z['partition_class']
            box=[int(v) for v in z['bbox']]
        where=np.zeros((144,144),bool)
        where[24:120,24:120]=True
        if (box!=loc['bbox'] or box!=[by*96-24,bx*96-24,(by+1)*96+24,(bx+1)*96+24]
                or core.dtype!=bool or not np.array_equal(core,where) or remaining.dtype!=bool
                or remaining.shape!=where.shape or np.any(remaining&~core) or remaining.sum()!=loc['cells']
                or context.shape!=core.shape or context.dtype.kind not in 'iu' or context.max()>20
                or context.min()<0 or not np.array_equal(context==20,remaining)):
            raise ValueError('Wrong crop extent, target cells or background categories for '+str([by,bx]))
        yy,xx=np.nonzero(remaining)
        native_y,native_x=box[0]+yy,box[1]+xx
        weights=tr.cell_area_km2(tr.latlon(native_y,native_x)[0])
        centre=[float(np.average(native_y,weights=weights)),float(np.average(native_x,weights=weights))]
        lat,lon=map(float,tr.latlon(*centre))
        if (not np.allclose(centre,loc['centroid_native_yx'],rtol=0,atol=0.000501)
                or not np.allclose([lat,lon],loc['centroid_latlon'],rtol=0,atol=0.000000501)
                or not np.allclose(tr.step_km(lat),loc['native_cell_km_yx'],rtol=0,atol=0.0000501)):
            raise ValueError('Centroid or geographic coordinates differ for '+str([by,bx]))
        # Show native partition details only in the broad residual background categories.
        display=context.copy()
        for broad,partition_id,detail in ((1,7,21),(1,9,22),(3,4,23),(3,5,24),(3,6,25)):
            display[(context==broad)&(partition==partition_id)]=detail
        image=Image.fromarray(colors[display]).resize((MAP,MAP),Image.Resampling.NEAREST)
        # Contrast the 96-cell core against the surrounding 24-cell strip. Dashes
        # are broken so tiny highlighted remnants at a block boundary stay visible.
        draw=ImageDraw.Draw(image)
        start,end=24*4-1,120*4
        for n in range(start,end,15):
            last=min(n+8,end)
            for a in (start,end):
                draw.line((n,a,last,a),fill='#faf7f2',width=3)
                draw.line((a,n,a,last),fill='#faf7f2',width=3)
                draw.line((n,a,last,a),fill='#45554f',width=1)
                draw.line((a,n,a,last),fill='#45554f',width=1)
        contacts=straddling_edges(context,remaining)
        if {doc['context_legend'][str(i)]:n for i,n in contacts.items()}!=loc['exclusive_face_counts']:
            raise ValueError('The measured neighbouring faces changed')
        patches.append(dict(number=number,block=[by,bx],instance=loc['instance'],cells=loc['cells'],
            bbox=box,centroid_native_yx=centre,centroid_latlon=[lat,lon],file_sha256=loc['file_sha256'],
            present=sorted(map(int,np.unique(display))),contacts=contacts,image=image,target=remaining,
            nearest_feature=loc['nearest_mapped_edges'][0]))
    return patches


def overview(page,pen,x,y,patches,data):
    label(pen,(x,y),'Locations on the LP sheet',32,'title')
    label(pen,(x,y+47),'Lishan and Palantine',20,'body',MUTED)
    rel,identity=INPUTS['partition']
    path=data/rel
    if digest(path)!=identity:
        raise ValueError('Native LP partition identity differs')
    w,h=MAP,round(MAP*BOX[2]/BOX[3])
    ys=((np.arange(h)+.5)*BOX[2]/h).astype(int)
    xs=((np.arange(w)+.5)*BOX[3]/w).astype(int)
    with np.load(path,allow_pickle=False) as z:
        classes=z['cls'][np.ix_(ys,xs)]
        ids=z['lake_id'][np.ix_(ys,xs)]
    land=(classes>=4)&(ids==0)
    coast=np.empty((h,w,3),np.uint8)
    coast[:]=ImageColor.getrgb('#d3e7e8')
    coast[land]=ImageColor.getrgb('#d9d6bf')
    outline=np.zeros_like(land)
    outline[1:]|=land[1:]!=land[:-1]
    outline[:,1:]|=land[:,1:]!=land[:,:-1]
    coast[outline]=ImageColor.getrgb('#8b9e93')
    dy=y+83+(MAP-h)//2
    page.paste(Image.fromarray(coast),(x,dy))
    pen.rectangle((x,dy,x+w-1,dy+h-1),outline=RULE,width=2)
    points=[(x+(p['centroid_native_yx'][1]+.5)*w/BOX[3],
             dy+(p['centroid_native_yx'][0]+.5)*h/BOX[2]) for p in patches]
    labels=[]
    for number,(px,py) in enumerate(points,1):
        options=[(px+r*math.cos(a*math.pi/6),py+r*math.sin(a*math.pi/6))
                 for r in (24,38,50,67) for a in (9,0,3,6,10,8,2,4,1,5,7,11)]
        selected=next(((cx,cy) for cx,cy in options if x+15<cx<x+w-15 and dy+15<cy<dy+h-15
                       and all(math.hypot(cx-px1,cy-py1)>16 for px1,py1 in points)
                       and all(math.hypot(cx-cx1,cy-cy1)>31 for cx1,cy1 in labels)),None)
        if selected is None:
            raise ValueError('Could not place separate locator numerals')
        cx,cy=selected
        labels.append(selected)
        pen.line((px,py,cx,cy),fill=INK,width=2)
        pen.ellipse((px-2,py-2,px+2,py+2),fill=INK)
    for i,(cx,cy) in enumerate(labels,1):
        pen.ellipse((cx-13,cy-13,cx+13,cy+13),fill=INK)
        label(pen,(cx,cy),str(i),18,'bold',PAPER,'mm')
    label(pen,(x,y+MAP+99),'North at top on all nine maps.',22,'body',MUTED)
    return dict(native_partition_sha256=identity,rectangle=[x,dy,x+w,dy+h],
                patch_centres_xy=points,number_centres_xy=labels)


def panel(page,pen,x,y,p,tr):
    number=p['number']
    by,bx=p['block']
    label(pen,(x,y),f'{number}   {p["instance"]}',33,'title')
    label(pen,(x+MAP,y+8),f'Block {by} / {bx}',25,'mono',INK,'rt')
    lat,lon=p['centroid_latlon']
    label(pen,(x,y+47),loc_text(lat,lon),22,'body',MUTED)
    label(pen,(x+MAP,y+47),f'{p["cells"]:,} cells',21,'body',MUTED,'rt')
    page.paste(p['image'],(x,y+83))
    pen.rectangle((x,y+83,x+MAP-1,y+83+MAP-1),outline=RULE,width=1)
    # Each native pixel has a latitude-specific EW width. Show both directions
    # with their own physical bar since the close-ups preserve square raster cells.
    ns,ew=map(float,tr.step_km(lat))
    delta=tr.latlon(p['centroid_native_yx'][0],p['centroid_native_yx'][1]+1)[1]-lon
    ew_check=metric.RADIUS_KM*math.cos(math.radians(lat))*math.radians(float(delta))
    dlat=tr.latlon(p['centroid_native_yx'][0]+1,p['centroid_native_yx'][1])[0]-lat
    ns_check=metric.RADIUS_KM*abs(math.radians(float(dlat)))
    if not np.allclose([ew,ns],[ew_check,ns_check],rtol=1e-8,atol=1e-8):
        raise ValueError('Physical scale readback failed')
    km=20
    py=y+MAP+104
    for pos,heading,km_step in ((x,'E–W',ew),(x+MAP//2,'N–S',ns)):
        length=km*4/km_step
        pen.line((pos,py,pos+length,py),fill=INK,width=3)
        for end in (pos,pos+length):
            pen.line((end,py-4,end,py+4),fill=INK,width=2)
        label(pen,(pos+length+8,py-2),f'{km} km {heading}',17,'body',MUTED,'lm')
    p['scale']=dict(km=km,east_west_pixels=km*4/ew,north_south_pixels=km*4/ns,
                    latitude_deg=lat,east_west_km_per_native_cell=ew,north_south_km_per_native_cell=ns)
    near=p['nearest_feature']
    feature=near['feature']
    if feature.startswith('LP-') and feature[3:].isdigit():
        feature+=' rough country'
    caption=f'Nearest mapped edge   {feature}   ·   {near["distance_km"]:.0f} km {near["direction_from_patch"]}'
    if font(19,'body').getlength(caption)>MAP:
        raise ValueError('Geographic reference exceeds its panel width')
    label(pen,(x,y+MAP+128),caption,19,'body',MUTED)


def render(out,data):
    declared.require_inside('lp',BOX,root=data)
    record=declared.record()
    # The native crops remain in their verified round. A later cartographic
    # owner must carry its own layout release even when reusing these crops.
    control=read(out.resolve().parents[1]/'CONTROL.json')
    if control.get('layouts_authorized')!=1 or control.get('layouts_started')!=1:
        raise ValueError('The individual-patch sheet requires its single layout release')
    if (read(HERE/'locations_r1_owner.result.json')['exit_code']!=0
            or record['declaration']['source_steep_review_sha256']!=digest(SCREEN)
            or record['registry_sha256']!=digest(HERE.parents[1]/'obligations/REGISTRY.json')
            or digest(data/TRANSFORM)!=TR_SHA):
        raise ValueError('Reviewed geography, registry or native registration changed')
    tr=NativeTransform.from_json(data/TRANSFORM)
    extent=geometry(tr)
    if digest(LOC/'LOCATIONS.json')!=LOC_SHA:
        raise ValueError('The measured location manifest changed')
    doc=read(LOC/'LOCATIONS.json')
    if (doc['registry_sha256']!=record['registry_sha256']
            or doc['screen_sha256']!=record['declaration']['source_steep_review_sha256']
            or doc['table_sha256']!=record['declaration']['source_block_table_sha256']):
        raise ValueError('The measured packet does not match the declared controls')
    patches=patch_inputs(tr,doc,read(SCREEN))
    used=set(i for p in patches for i in p['present'])
    legend=[20]+sorted(used-{20})
    leg_y=TOP+3*ROW
    height=leg_y+118+math.ceil(len(legend)/4)*42
    page=Image.new('RGB',(WIDTH,height),PAPER)
    pen=ImageDraw.Draw(page)
    pen.layout_boxes=[]
    label(pen,(BORDER,24),'LISHAN  /  PALANTINE',23,'bold',MUTED)
    label(pen,(BORDER,63),'Eight patches of plain',58,'title')
    label(pen,(WIDTH-BORDER,48),'Which terrain should each highlighted patch take?',36,'title',INK,'rt')
    label(pen,(WIDTH-BORDER,104),'Reply by number or district and block.',24,'body',MUTED,'rt')
    pen.line((BORDER,151,WIDTH-BORDER,151),fill=RULE,width=2)
    locator=overview(page,pen,BORDER,TOP,patches,data)
    for i,p in enumerate(patches,1):
        row,col=divmod(i,3)
        x,y=BORDER+col*(MAP+GAP),TOP+row*ROW
        panel(page,pen,x,y,p,tr)
        p['map_rectangle']=[x,y+83,x+MAP,y+83+MAP]
    pen.line((BORDER,leg_y-16,WIDTH-BORDER,leg_y-16),fill=RULE,width=2)
    label(pen,(BORDER,leg_y+8),'Terrain shown in the close-ups',31,'title')
    label(pen,(WIDTH-BORDER,leg_y+14),'Dashed frame   96 × 96 native cells   ·   Coordinates at patch centroid',
          22,'body',MUTED,'rt')
    for i,code in enumerate(legend):
        rr,cc=divmod(i,4)
        x=BORDER+cc*(WIDTH-2*BORDER)//4
        y=leg_y+63+rr*42
        pen.rectangle((x,y+1,x+31,y+24),fill=COLORS[code][1],outline='#939f93')
        label(pen,(x+42,y),COLORS[code][0],21)
    path=out/'LP_STEEP_LOCATIONS.png'
    for i,(words,(x0,y0,x1,y1)) in enumerate(pen.layout_boxes):
        if x0<0 or y0<0 or x1>WIDTH or y1>height:
            raise ValueError('Text outside sheet: '+words)
        for other,(x2,y2,x3,y3) in pen.layout_boxes[:i]:
            if max(x0,x2)<min(x1,x3) and max(y0,y2)<min(y1,y3):
                raise ValueError(f'Text overlaps: {other} / {words}')
    page.save(path,format='PNG',optimize=True)
    with Image.open(path) as saved:
        if saved.size!=(WIDTH,height):
            raise ValueError('The saved plate changed dimensions')
        highlight=np.array(ImageColor.getrgb(COLORS[20][1]),np.uint8)
        for p in patches:
            cell_centres=np.array(saved.crop(p['map_rectangle']))[2::4,2::4]
            if not np.array_equal(np.all(cell_centres==highlight,axis=-1),p['target']):
                raise ValueError('The highlighted cell centres differ from the signed review footprint')
    receipt=dict(plate=path.name,sha256=digest(path),dimensions_px=[WIDTH,height],layouts=1,
        locations_sha256=digest(LOC/'LOCATIONS.json'),steep_sha256=digest(SCREEN),
        locator=locator,registration_sha256=TR_SHA,text_boxes=pen.layout_boxes,
        overlapping_or_clipped_labels=0,matching_highlight_cell_centres=sum(p['cells'] for p in patches),
        registry_sha256=record['registry_sha256'],lp_nwse=extent,planet_radius_km=metric.RADIUS_KM,
        displayed_context_codes={c:COLORS[c][0] for c in legend},
        locations=[{k:v for k,v in p.items() if k not in ('image','target')} for p in patches],
        new_terrain_attempts=0)
    (out/'LAYOUT.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    if sum(f.stat().st_size for f in out.iterdir() if f.is_file())>3_500_000:
        raise ValueError('Single-sheet output budget exceeded')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        render(args.out,Path(os.environ['CEAROI_ROOT']))
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
