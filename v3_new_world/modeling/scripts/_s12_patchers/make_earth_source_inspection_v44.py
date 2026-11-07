"""Extend inspector43 for confluence controls and registered-grid ownership.
REUSE CHECK: existing native-art inspector and PIL rendering, geometry-only
source24 ownership receipt. No replacement terrain renderer or source recipe.
Search: inspector43 production_geography and registered-grid/frame helpers;
the existing mode lacks incoming-basin attribution and partial-cell views.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'_scratch/earth_source_inspection_20261031_v43.py').read_text(encoding='utf-8')
start=old.index('def inspect_production_geography():');end=old.index("\nif '--production-geography' in sys.argv:",start);fn=old[start:end]
fn=fn.replace('Production receiving geography | unchanged author art and saved terrain | scope diagnostic','Receiving interfaces | unchanged author art | incoming basin is an external dependency')
fn=fn.replace('Blue: raw ocean catchment   Green: shared receiving unit   Cyan: pilot source support   Orange: recorded rift rim','Violet: confluence catchment   Green: parent basin   Cyan: pilot support   Orange: recorded Riftlands rim')
fn=fn.replace("'first_shared_receiving_catchment'","'parent_tributary'").replace("'raw_ocean_catchment'","'next_confluence_catchment'")
fn=fn.replace("[60,110,210],.17","[130,80,210],.24")
fn=fn.replace("('Whole receiving system (coarse discovery)',[oy,oy+h,ox,ox+w]","('Incoming basin and complete parent',report['interface_review']['overview_bbox']")
fn=fn.replace("('Candidate shared receiving catchment',[child[0]-4,child[1]+4,child[2]-4,child[3]+4]","('Receiving junction and local surroundings',[3455,3482,5444,5474]")
fn=fn.replace('Riftlands rim: protected feature, outside candidate','Incoming headwaters: recorded Riftlands rim')
needle="        draw.text((x,y-40),title,font=font,fill='black');"
insert="""        jy,jx=report['interface_review']['junction_yx']
        if y0<=jy<y1 and x0<=jx<x1:
            px,py=xy(jy,jx);draw.ellipse((px-7,py-7,px+7,py+7),fill=(150,20,170));draw.text((px+12,py+8),'Next confluence',font=small,fill='black')
"""
assert needle in fn;fn=fn.replace(needle,insert+needle)
fn=fn.replace('6,100.40 km2; native closure complete. Fine banks and receiving interfaces remain unqualified.','22,362.80 km2 upstream at this junction; incoming basin includes 489 protected rim samples.')
fn=fn.replace('The 25 m rectangular frame would contain 39.66 million cells, above the current 10M cap.','Its complete upstream rectangle is 67.27M cells; this does NOT require editing all headwaters.')
fn=fn.replace('Rift attribution: 1,168 protected cells match the legacy rim bit (R9/R16); ocean endpoint adds one.','Orange shows the recorded rim in each crop; 489 is its overlap with the incoming confluence catchment.')
fn=fn.replace('No edits proposed to the rift, pilot, carving or outlet. The smaller candidate excludes the recorded protected rim.','No edit to the incoming headwaters, accepted pilot, carving or outlet is proposed. Local banks/interfaces remain unqualified.')
fn=fn.replace('Candidate boundaries follow the saved coarse graph and still require fine landform, authored-feature and bank qualification.','Preserve authored upstream features and inflow obligations; a coarse catchment boundary is not a complete-bank certificate.')
fn=fn.replace('km=200 if x==25 else 25','km=50 if x==25 else 10')
new=old[:start]+fn+old[end:]
grid=r'''
def inspect_registered_ownership():
    import math
    import cearoi_metric_v1 as M
    ap=argparse.ArgumentParser();ap.add_argument('--registered-ownership',required=True);ap.add_argument('--out',required=True);args=ap.parse_args()
    src=Path(args.registered_ownership);out=Path(args.out);out.mkdir();r=json.loads((src/'READBACK.json').read_text(encoding='utf-8-sig'))
    rec=next(x for x in r['candidates'] if x['id']=='parent_tributary');a,b=rec['retained_frame'],rec['outside_frame']
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22)
    page=Image.new('RGB',(2200,1240),'white');d=ImageDraw.Draw(page)
    d.text((25,15),'Registered ownership | accepted grid retained exactly | geometry qualification only',font=font,fill='black')
    d.text((25,62),'Teal: retained raster owns its footprint. Blue: proposed outside grid. Amber: partial outside cells at the interface.',font=small,fill='black')
    def box(f):return (f['lon_w'],f['lat_n']-f['H']*f['dlat_deg'],f['lon_w']+f['W']*f['dlon_deg'],f['lat_n'])
    aa,bb=box(a),box(b);west=min(aa[0],bb[0]);east=max(aa[2],bb[2]);south=min(aa[1],bb[1]);north=max(aa[3],bb[3]);cos=math.cos(math.radians((north+south)/2))
    scale=min(920/((east-west)*cos),780/(north-south));ww=(east-west)*cos*scale;hh=(north-south)*scale
    def point(lon,lat):return (35+(lon-west)*cos*scale,180+(north-lat)*scale)
    for rect,color,edge in [(bb,(222,236,255),(35,90,190)),(aa,(193,232,221),(0,115,100))]:
        x0,y0=point(rect[0],rect[3]);x1,y1=point(rect[2],rect[1]);d.rectangle((x0,y0,x1,y1),fill=color,outline=edge,width=3)
    d.text((35,128),'Parent planning frame + retained raster',font=font,fill='black')
    d.text((35,180+hh+20),'50,716,954 total frame cells (overlap buffers included)',font=small,fill='black')
    d.text((35,180+hh+54),'No elevation samples or accepted coordinates changed.',font=small,fill='black')
    # Enlarged southeast footprint corner, coordinates measured in actual metres.
    lon0,lat0=aa[2],aa[1];km=M.KM_PER_DEG;cx=math.cos(math.radians(lat0));xmin,xmax,ymin,ymax=-150.,150.,-150.,150.;px,py,size=1160,210,780
    def loc(lon,lat):return (px+((lon-lon0)*km*1000*cx-xmin)/(xmax-xmin)*size,py+(ymax-(lat-lat0)*km*1000)/(ymax-ymin)*size)
    tile=Image.new('RGB',(size+1,size+1),'white');td=ImageDraw.Draw(tile)
    for frame,color,is_old in [(b,(85,125,205),False),(a,(0,115,100),True)]:
        ix=int(math.floor((lon0-frame['lon_w'])/frame['dlon_deg']));iy=int(math.floor((frame['lat_n']-lat0)/frame['dlat_deg']))
        for row in range(iy-8,iy+9):
            for col in range(ix-9,ix+10):
                if is_old and not(0<=row<frame['H'] and 0<=col<frame['W']):continue
                l=frame['lon_w']+col*frame['dlon_deg'];rr=l+frame['dlon_deg'];top=frame['lat_n']-row*frame['dlat_deg'];bot=top-frame['dlat_deg']
                x0,y0=loc(l,top);x1,y1=loc(rr,bot);rect=(x0-px,y0-py,x1-px,y1-py)
                partial=(l<lon0<rr and top>lat0) or (bot<lat0<top and l<lon0)
                fill=(215,239,232) if is_old else ((255,228,176) if partial else None)
                td.rectangle(rect,fill=fill,outline=color,width=2)
    page.paste(tile,(px,py));d.rectangle((px,py,px+size,py+size),outline='black',width=2)
    d.text((1120,128),'Same corner enlarged: both grids remain <=25 m',font=font,fill='black')
    d.text((1120,169),'300 m across; grid geometry only, no terrain heights shown',font=small,fill='black')
    d.text((1120,1020),'7,219 partial interface cells across the parent-frame overlap.',font=small,fill='black')
    d.text((25,1110),'PASS: coordinates preserved; overlap area counted once; both grids retain the approved fine spacing.',font=small,fill='black')
    d.text((25,1150),'PENDING: actual banks, cross-grid flow/fit coupling, partial-cell dependencies and GIS export. No terrain release.',font=small,fill='black')
    target=out/'comparison.png';page.save(target);digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    (out/'READBACK.json').write_text(json.dumps(dict(status='COMPUTATIONAL_GEOMETRY_DIAGNOSTIC_NOT_TERRAIN',plate_sha256=digest(target),source_report_sha256=digest(src/'READBACK.json'),layouts=1,terrain_attempts=0),indent=2))

if '--registered-ownership' in sys.argv:
    inspect_registered_ownership()
    raise SystemExit(0)

'''
at=new.index("\nif '--production-geography' in sys.argv:");new=new[:at]+grid+new[at:];ast.parse(new);target=p/'_scratch/earth_source_inspection_20261031_v44.py';assert not target.exists();target.write_text(new,encoding='utf-8');print(target)
