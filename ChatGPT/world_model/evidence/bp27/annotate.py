"""Add geographic coordinates, a Cëaroi scale, a locator and the district index to the existing plate."""
import argparse
import math
import os
from pathlib import Path
import traceback

from PIL import Image, ImageDraw

import cearoi_metric_v1 as metric
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from cartography import H, W, INK, PAPER, font
from map_inputs import AUTHORITY, BD, BOX, HERE, REG, ROOT, digest, read, write
from render import PANEL_L, PANEL_Y, MUTED, RULE, text

BASE = HERE/'render_r1/out/LP_TERRAIN_BINDINGS.png'
TABLE = BD/'blocks_r1/out/BLOCK_BINDINGS.json'
REGISTRATION='v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
REGISTRATION_SHA='c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'
BASE_SHA='d4c83379f584452f6a7de0e6aac65b2cf6f47123c60d04975fd7d0097825019e'
TABLE_SHA='cb7357fdccf97689d9e9df5eae0ba1ed3d29167b7e35616224e7216cd9979d29'


def prepare(data):
    reg=Registry(str(data),str(REG))
    result=reg.check({'bbox':BOX})
    old={r['obligation_id']:r for r in read(HERE/'OBLIGATIONS.json')['accept']}
    reason={
        'OBL-D109-POWERED-NAVIGATION':'Keep the signed bidirectional inland passage text and the sole sea-falls barrier.',
        'OBL-D109-SARAL-HIGH-PLAINS':'Keep the orange regional Saral target in metres and its outward transition.',
        'OBL-D109-SHORELINES':'Keep the independently signed levels of the four named lakes.',
        **{'OBL-D109-SHORE-'+n:'Keep the signed water stage at the named lake on the existing plate.'
           for n in ('CARRAND','OSUL','WURAN','SARAL')}}
    entries=[]
    for oid in result['blocking']:
        why=reason[oid] if oid in reason else old[oid]['reason']
        entries.append(dict(obligation_id=oid,reason='Add geographic reference annotations to the reviewed map. '+why,
                            authority=AUTHORITY))
    if (digest(data/REGISTRATION)!=REGISTRATION_SHA or digest(BASE)!=BASE_SHA or digest(TABLE)!=TABLE_SHA
            or read(TABLE)['source_sha256'][REGISTRATION]!=REGISTRATION_SHA):
        raise ValueError('Original map, table or registration identity changed')
    write(HERE/'ANNOTATION_INPUTS.json',dict(base_sha256=BASE_SHA,table_sha256=TABLE_SHA,
        registration=REGISTRATION,registration_sha256=REGISTRATION_SHA,registry_sha256=digest(REG),
        radius_library_sha256=digest(ROOT/'v3_new_world/modeling/scripts/cearoi_metric_v1.py'),
        transform_library_sha256=digest(ROOT/'v3_new_world/modeling/scripts/cearoi_native_geom_v1.py'),
        previous_receipt_sha256=digest(HERE/'LAYOUT_BASE.json')))
    write(HERE/'OBLIGATIONS_ANNOTATION.json',dict(regions=[dict(sheet='lp',bbox=BOX)],accept=entries,
        annotation_inputs_sha256=digest(HERE/'ANNOTATION_INPUTS.json'),scope='same_layout_geographic_annotation'))


def index_rows(doc):
    cols=doc['columns']
    grouped={i:[] for i in sorted(doc['instances'])}
    for raw in doc['rows']:
        r=dict(zip(cols,raw))
        if r['instance']:
            grouped[r['instance']].append((r['block_y'],r['block_x'],r['land_final_cells']))
    result=[]
    for iid,blocks in grouped.items():
        weight=sum(n for _,_,n in blocks)
        mean_y=sum(y*n for y,x,n in blocks)/weight
        mean_x=sum(x*n for y,x,n in blocks)/weight
        y,x,_=min(blocks,key=lambda b:((b[0]-mean_y)**2+(b[1]-mean_x)**2,-b[2],b[0],b[1]))
        result.append([iid,y,x])
    if len(result)!=105:
        raise ValueError('Each named instance requires a valid owned block in the index')
    return result


def annotate(out,data):
    declared.require_inside('lp',BOX,root=data)
    packet=read(HERE/'ANNOTATION_INPUTS.json')
    if (declared.record()['declaration']['annotation_inputs_sha256']!=digest(HERE/'ANNOTATION_INPUTS.json')
            or declared.record()['registry_sha256']!=packet['registry_sha256']
            or digest(data/REGISTRATION)!=REGISTRATION_SHA or digest(BASE)!=BASE_SHA or digest(TABLE)!=TABLE_SHA
            or digest(ROOT/'v3_new_world/modeling/scripts/cearoi_metric_v1.py')!=packet['radius_library_sha256']
            or digest(ROOT/'v3_new_world/modeling/scripts/cearoi_native_geom_v1.py')!=packet['transform_library_sha256']):
        raise ValueError('A signed annotation input changed')
    tr=NativeTransform.from_json(data/REGISTRATION)
    north,west=map(float,tr.latlon(-.5,-.5))
    south,east=map(float,tr.latlon(BOX[2]-.5,BOX[3]-.5))
    if not (north>south and east>west and tr.t['rotation_deg']==0 and not tr.reflect):
        raise ValueError('Expected north-up LP native geography')
    def locy(lat):
        return PANEL_Y+H*(north-lat)/(north-south)
    def locx(lon):
        return PANEL_L+W*(lon-west)/(east-west)
    rows=index_rows(read(TABLE))
    with Image.open(BASE) as base:
        base.load()
        if base.size!=(3100,2180):
            raise ValueError('Original panel geometry changed')
        page=Image.new('RGB',(base.width,2490),PAPER)
        page.paste(base)
    pen=ImageDraw.Draw(page)
    # Keep geographic coordinates on the left panel and native block addresses on the right.
    pen.rectangle((1,PANEL_Y-1,PANEL_L-1,PANEL_Y+H+42),fill=PAPER)
    pen.rectangle((PANEL_L,PANEL_Y+H,PANEL_L+W+2,PANEL_Y+H+41),fill=PAPER)
    ticks={'latitude':[],'longitude':[]}
    for lat in range(math.ceil(south/20)*20,math.floor(north/20)*20+1,20):
        y=round(locy(lat))
        label=f'{abs(lat)}°'+('N' if lat>0 else ('S' if lat<0 else ''))
        pen.line((PANEL_L-8,y,PANEL_L+5,y),fill=MUTED,width=2)
        text(pen,PANEL_L-12,y,label,17,'regular',MUTED,anchor='rm')
        ticks['latitude'].append([lat,y])
    for lon in range(math.ceil(west/20)*20,math.floor(east/20)*20+1,20):
        x=round(locx(lon))
        pen.line((x,PANEL_Y+H-6,x,PANEL_Y+H+6),fill=MUTED,width=2)
        text(pen,x,PANEL_Y+H+10,f'{lon}°E',17,'regular',MUTED,anchor='mt')
        ticks['longitude'].append([lon,x])
    # A physical scale at a stated parallel uses this planet's radius and true EW native spacing.
    lat=10.0
    km=1000
    _,ew=tr.step_km(lat)
    bar=km*W/(BOX[3]*float(ew))
    delta=(east-west)*bar/W
    measured=metric.RADIUS_KM*math.cos(math.radians(lat))*math.radians(delta)
    if not math.isclose(measured,km,abs_tol=.00001):
        raise ValueError('Independent parallel-distance check failed')
    dx=PANEL_L+W-236
    y=round(locy(lat))
    pen.rounded_rectangle((dx-11,y-34,dx+219,y+14),6,fill=PAPER,outline='#bdcac0',width=1)
    text(pen,dx,y-28,'1,000 km  ·  at 10°N',17,'bold',INK)
    pen.line((dx,y,dx+bar,y),fill=INK,width=4)
    for x in (dx,dx+bar/2,dx+bar):
        pen.line((x,y-5,x,y+3),fill=INK,width=2)
    # A full-planet graticule locates the actual sheet bounds in geographic coordinates.
    left,top,width,height=2430,12,209,105
    def globe(lon,lat):
        return left+width*lon/360,top+height*(90-lat)/180
    pen.rectangle((left,top,left+width,top+height),fill='#eaf1eb',outline=RULE,width=1)
    for lon in (60,120,180,240,300):
        x,_=globe(lon,0)
        pen.line((x,top,x,top+height),fill='#c3d3ca')
    for angle in (-60,-30,0,30,60):
        _,line=globe(0,angle)
        pen.line((left,line,left+width,line),fill='#abc2b5' if angle==0 else '#c3d3ca')
    a,b=globe(west,north)
    c,d=globe(east,south)
    pen.rectangle((a,b,c,d),fill='#e5ca88',outline='#785a25',width=2)
    text(pen,(a+c)/2,(b+d)/2,'LP',17,'bold',INK,anchor='mm')
    text(pen,left+width+15,top+36,'LP on Cëaroi',18,'bold',MUTED)
    text(pen,left+width+15,top+63,'0°–360°E',15,'regular',MUTED)
    text(pen,1220,53,'Correct any block or instance by ID.',34,'serif')
    text(pen,1221,103,'Use the map’s row / column or the LP-E number in the index.',20,'regular',MUTED)
    # Every entry names a block belonging to that instance, including single-block islands.
    text(pen,75,2189,'District index',28,'bold')
    text(pen,280,2196,'Each LP-E number is followed by one representative block row / column in that district.',22,'regular',MUTED)
    for i,(iid,by,bx) in enumerate(rows):
        col,row=divmod(i,7)
        text(pen,75+col*197,2243+row*30,f'{iid[-3:]}  {by:02d}/{bx:02d}',21,'mono')
    pen.line((74,2464,3025,2464),fill=RULE,width=2)
    result=out/'LP_TERRAIN_BINDINGS.png'
    page.save(result,format='PNG',optimize=True)
    with Image.open(result) as saved, Image.open(BASE) as original:
        saved.load()
        # The review proposals panel remains pixel-identical to the original approved layout.
        box=(1585,224,3025,1555)
        if saved.crop(box).tobytes()!=original.crop(box).tobytes():
            raise ValueError('Annotation unexpectedly changed the block-proposal map')
    write(out/'ANNOTATION.json',dict(plate_sha256=digest(result),original_sha256=BASE_SHA,
          source_table_sha256=TABLE_SHA,registration_sha256=REGISTRATION_SHA,
          layout_changes=0,terrain_attempts=0,dimensions_px=list(page.size),
          radius_km=metric.RADIUS_KM,scale_parallel_deg=lat,scale_target_km=km,scale_pixels=bar,
          scale_readback_km=measured,extent_nwse=[north,west,south,east],graticule=ticks,
          district_lookup=rows,original_proposal_panel_pixel_identical=True))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prepare',action='store_true')
    for key in ('root','out','work'):
        p.add_argument('--'+key,type=Path)
    args=p.parse_args()
    data=Path(os.environ['CEAROI_ROOT'])
    if args.prepare:
        prepare(data)
    else:
        args.out.mkdir(exist_ok=True,parents=True)
        try:
            annotate(args.out,data)
        except Exception:
            (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
            raise
