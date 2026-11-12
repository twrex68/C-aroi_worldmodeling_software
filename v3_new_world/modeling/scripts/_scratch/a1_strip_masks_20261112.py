"""Registered conservative exclusions, preserving all accepted source frames.
Reuse the Spanish review buffers; whole-feature holds are review choices.
No source elevations are changed and no proposed cells are admitted here.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy.ndimage import distance_transform_edt,label
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--supplement',action='store_true');ap.add_argument('--final',action='store_true');args=ap.parse_args();O=args.out;O.mkdir()
screen=read(B/('a1_strip_cache_final_20261112/out/REPORT.json' if args.final else 'a1_strip_cache_finish_20261112/out/REPORT.json' if args.supplement else 'a1_strip_screen_20261112/out/REPORT.json'))['results']
current=read(B/'spain_confirmation_20261111/out/APPROVAL.json')
# Image index, normalized left/top/right/bottom, visual interpretation.
boxes={
 'campina_cordoba_south':[(k,0,0,1,1,'unresolved orchard/settlement/works mosaic held') for k in range(5)],
 'campina_cordoba_extension':[
 (0,0,0,1,1,'missing fine imagery'),
 (1,.28,0,.62,1,'river/settlement and industrial corridor'),(1,.6,.35,.83,.62,'urban eastern fringe'),
 (1,0,.59,.19,.79,'industrial works'),(1,.65,0,1,.3,'orchard and pond mosaic'),
 (2,0,0,.2,1,'western woody/bright earthworks ambiguity'),(2,.62,0,1,1,'eastern orchard/pond mosaic'),
 (2,.4,0,.58,.2,'northern orchard strip'),(2,.28,.87,.58,1,'southern pond/altered depression')],
 'campina_guadalete_south':[(k,0,0,1,1,reason) for k,reason in [(0,'urban/harbour and altered coast'),(1,'alluvial industrial/irrigated mosaic'),(4,'reservoir/woodland/works mosaic')]]+[
 (2,0,0,1,.55,'main alluvial/settlement corridor'),(2,.52,.55,1,1,'wooded river and orchard mosaic'),
 (2,0,.42,.16,.65,'pond and wet margin'),
 (3,0,0,.34,1,'river/settlement/woodland and orchard fringe'),(3,.34,0,1,.32,'solar works and altered northern plain'),
 (3,.69,.32,1,1,'woodland and settlement eastern corridor'),(3,.34,.65,.55,1,'woodland and orchard southwest mosaic'),
 (3,.55,.65,.75,.8,'southern woodland block')],
 'campina_guadalete_extension':[(k,0,0,1,1,'drained/engineered alluvial plain held') for k in (0,1)]+[
 (2,0,0,1,.42,'engineered plain, solar works and town'),(2,0,.42,.65,1,'alluvial irrigation and reservoir'),
 (2,.88,.42,1,.72,'urban/transport fringe'),
 (3,0,0,.32,.65,'town and altered western plain'),(3,.32,0,.66,.16,'irrigated northern plain'),
 (3,.65,.54,.79,.68,'settlement and works'),(3,.8,.58,1,1,'woody dissected southeast'),
 (3,.05,.65,.25,.85,'linear settlement and works'),
 (4,0,.62,1,1,'southern woody/orchard/quarry mosaic'),(4,0,.35,.3,.65,'western orchard/woodland fringe'),
 (4,.7,0,.87,.4,'reservoir and receiving corridor')]
}
lines={
 'campina_cordoba_extension':[(1,[(0,.73),(.25,.7),(.43,.68),(.61,.59),(.8,.52),(1,.31)]),
 (2,[(.32,0),(.28,.2),(.24,.4),(.2,.6),(.16,1)]),(2,[(.24,.61),(.4,.6),(.62,.66)])],
 'campina_guadalete_south':[(2,[(0,.64),(.16,.82),(.2,1)]),(2,[(.3,.55),(.31,.69),(.29,1)]),
 (3,[(.34,.25),(.5,.35),(.69,.45)]),(3,[(.34,.66),(.6,.7),(.69,.77)])],
 'campina_guadalete_extension':[(2,[(.88,.42),(.93,.58),(.91,.76),(.81,1)]),
 (3,[(0,.65),(.3,.64),(.48,.71)]),(3,[(.16,1),(.38,.88),(.57,.75),(.8,.64),(1,.65)]),
 (3,[(.32,.24),(.55,.22),(.76,.15),(1,.14)]),
 (4,[(.02,0),(.07,.15),(.1,.32),(.07,.5),(.03,.62)]),(4,[(.25,.17),(.45,.4),(.52,.62)])]
}
if args.supplement or args.final:
    boxes['campina_cordoba_extension'][0]=(0,0,0,1,1,'retry inspected: altered lowland/settlement/orchard mosaic held')
    boxes['campina_guadalete_east']=[
        (0,0,0,.18,1,'western woody/orchard ambiguity'),(0,.18,.6,.43,.85,'town and surrounding works'),
        (0,.3,.04,.46,.14,'orchard and worked plots'),(0,.7,0,.88,.15,'northern woody fringe'),(0,.6,.78,.94,1,'southern woodland'),
        (1,.65,0,1,1,'reservoir, settlements and wooded eastern ground'),(1,0,.8,1,1,'southern reservoir/settlement context'),
        (1,.4,.25,.7,.52,'quarries and plantation block'),(1,.4,0,.5,.15,'northern orchard strip'),
        (2,0,0,.75,1,'main river/urban/quarry/woodland mosaic'),(2,.75,0,1,.22,'northern woodland'),(2,.75,.75,1,1,'reservoir and wooded margins')]
    lines['campina_guadalete_east']=[
        (0,[(.23,1),(.32,.6),(.51,.4),(.75,.33),(1,.29)]),(0,[(.3,0),(.39,.1),(.5,.17),(.7,.18),(.84,.21),(1,.18)]),
        (1,[(0,.42),(.16,.37),(.35,.34),(.49,.33),(.65,.38)]),(1,[(.4,.52),(.25,.75),(.19,.8)]),
        (2,[(.75,.55),(.8,.7),(.91,.8)])]
if args.final:
    boxes['campina_cordoba_northwest']=[(k,0,0,1,1,'settlement/solar works/orchard mosaic held after imagery inspection') for k in (0,1)]
    boxes['campina_guadalete_westmid']=[(0,0,0,.25,.32,'flat altered northwestern field context'),(0,.4,.02,.48,.15,'woodland block'),
        (0,.85,.42,1,.68,'eastern settlement/woody fringe'),(0,.52,.12,.65,.25,'orchard/woody slope'),(0,.73,.85,.81,.91,'estate works'),
        (0,0,.32,.18,.55,'western woody field mosaic')]
    lines['campina_guadalete_westmid']=[(0,[(0,.7),(.08,.65),(.2,.5),(.55,.2),(.65,0)]),
        (0,[(.74,0),(.76,.15),(.67,.3),(.57,.4),(.49,.55),(.4,.7),(.39,.85),(.4,1)]),
        (0,[(0,.72),(.25,.65),(.5,.65)])]
def buffer(x,m):return distance_transform_edt(~x,sampling=25)<=m if x.any() else np.zeros(x.shape,bool)
rows=[]
for row in screen:
    name=row['source'];ident=row['id'];assert sha(R/row['grid_path'])==row['grid_sha256'] and sha(R/row['cache'])==row['cache_sha256']
    with rasterio.open(R/row['grid_path']) as ds:z=ds.read(1);valid=ds.read_masks(1)>0;t=ds.transform;crs=ds.crs
    with np.load(R/row['cache']) as f:m={k:f[k] for k in f.files if k!='photo'}
    with rasterio.open(R/next(r for r in current['additions'] if r['source_id']==name)['grid_path']) as old:l,b,r,n=old.bounds
    yy,xx=np.indices(z.shape);x=t.c+(xx+.5)*25;y=t.f-(yy+.5)*25
    m['prior_grid']=(x>=l)&(x<r)&(y>b)&(y<=n)
    m['manual']=np.zeros(z.shape,bool)
    def tile_frame(index):
        # Missing Cordoba top image retains its known requested registration.
        if ident in ('campina_cordoba_extension','campina_guadalete_east','campina_guadalete_westmid'):return index*400,0,400,404
        return 0,index*400,404,400
    for k,x0,y0,x1,y1,reason in boxes[ident]:
        rr,cc,h,w=tile_frame(k);m['manual'][rr+int(y0*h):rr+int(np.ceil(y1*h)),cc+int(x0*w):cc+int(np.ceil(x1*w))]=True
    shapes=[]
    for k,pts in lines.get(ident,[]):
        rr,cc,h,w=tile_frame(k);shapes.append((dict(type='LineString',coordinates=[list(t*(cc+x*w,rr+y*h)) for x,y in pts]),1))
    if shapes:m['manual']|=rasterize(shapes,out_shape=z.shape,transform=t,all_touched=True,dtype='uint8').astype(bool)
    features=(read(B/'a1_strip_supplement_20261112/out/REPORT.json')['features'] if row['kind']=='east' else read(B/('a1_strip_features_20261112/out/REPORT.json' if row['kind']=='south' else 'a1_extension_features_20261112/out/REPORT.json'))['results']);used=[]
    if row['kind'] in ('northwest','westmid'):features=read(B/('a1_'+row['kind']+'_evidence_20261112/out/REPORT.json'))['features']
    for collection in ['standingwater','wetland','roadlink']:
        item=next(v for v in features if v['source']==name and v['collection']==collection)
        shapes=[]
        if 'path' in item:
            assert sha(R/item['path'])==item['sha256']
            shapes=[(transform_geom('EPSG:4326',crs,v['geometry']),1) for v in read(R/item['path'])['features'] if v.get('geometry')]
        m[collection]=rasterize(shapes,out_shape=z.shape,transform=t,all_touched=True,dtype='uint8').astype(bool) if shapes else np.zeros(z.shape,bool)
        used.append(item)
    cuts=[('prior_grid_50m',buffer(m['prior_grid'],50)),('manual_100m',buffer(m['manual'],100)),
        ('water_wetland_150m',buffer(m['standingwater']|m['wetland'],150)),('partial_roads_100m',buffer(m['roadlink'],100)),
        ('nonpositive_150m',buffer((z<=0)|~valid,150)),('coherent_dark_75m',buffer(m['dark'],75)),('fine_bright_75m',buffer(m['bright'],75)),
        ('image_edge_100m',distance_transform_edt(np.pad(m['coverage'],1),sampling=25)[1:-1,1:-1]<=100)]
    proposed=np.ones(z.shape,bool);removed={}
    for key,cut in cuts:removed[key]=int((proposed&cut).sum())/1600;proposed&=~cut;m[key]=cut
    groups,n=label(proposed,np.ones((3,3),bool));sizes=np.bincount(groups.ravel());small=sizes<1600;small[0]=False
    m['fragments_under_1km2']=small[groups];removed['fragments_under_1km2']=int((proposed&m['fragments_under_1km2']).sum())/1600;proposed&=~m['fragments_under_1km2'];m['proposed_addition']=proposed
    groups,n=label(proposed,np.ones((3,3),bool));areas=np.bincount(groups.ravel())[1:]/1600
    p=O/(ident+'.npz');np.savez_compressed(p,**m)
    gy,gx=np.gradient(z.astype(float),25);slopes=np.degrees(np.arctan(np.hypot(gx,gy)))
    rows.append(dict(row,masks=str(p.relative_to(R)),masks_sha256=sha(p),proposed_addition_km2=int(proposed.sum())/1600,removed_sequential_km2=removed,
        components=int(n),largest_component_km2=float(areas.max()) if n else 0,elevation_p05_p50_p95_m=np.percentile(z[proposed],[5,50,95]).tolist() if n else [],
        slope_p50_p95_deg=np.percentile(slopes[proposed],[50,95]).tolist() if n else [],manual_boxes=boxes[ident],manual_lines=lines.get(ident,[]),features=used))
addition=sum(r['proposed_addition_km2'] for r in rows)
result=dict(status='PROPOSED_EXCLUSIONS_AWAIT_CONFIRMATION',results=rows,proposed_addition_km2=addition,current_admitted_km2=current['admitted_area_km2'],
    hypothetical_admitted_km2=current['admitted_area_km2']+addition,hypothetical_shortfall_km2=214.765-addition,newly_admitted_km2=0,layouts=0,
    limitations='Dated imagery; missing image held; roads partial; local epoch/accuracy not measured. Conservative buffers and whole-feature holds are not classifiers or universal orchard exclusions. Eight examples remain eight; selection losses and no-copy adaptation remain future gates.')
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(areas={r['id']:r['proposed_addition_km2'] for r in rows},addition_km2=addition,shortfall_km2=214.765-addition)))
