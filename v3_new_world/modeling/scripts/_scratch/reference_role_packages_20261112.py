"""Candidate landscape roles, distinct from quality holds and old fitting masks.
REUSE CHECK: exact Spanish source phase, registered aerial caches, saved official
water/road features, and observed source-context plates. No heights modified.
Manual polygons are provisional interpretation, not a trained classifier.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.features import rasterize
from rasterio.warp import transform_geom,reproject,Resampling
from scipy.ndimage import distance_transform_edt,binary_erosion
from PIL import Image
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
source_report=B/'lc12/out/REPORT.json';sources=read(source_report)['sources'];rows=[]
def ident(p):return dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def bound(r):p=R/r['path'];assert sha(p)==r['sha256'];return p
def buf(a,metres):return distance_transform_edt(~a,sampling=25)<=metres if a.any() else np.zeros(a.shape,bool)
def poly(points,t,offset=0,width=1200,height=1600):
    coords=[list(t*(offset+x*width,y*height)) for x,y in points]
    return dict(type='Polygon',coordinates=[coords+[coords[0]]])
def rectangle(b):x0,y0,x1,y1=b;return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
# Boundaries are coarse visual interpretations on the full context, not
# exact geology contacts. An explicit 150 m band marks this uncertainty.
zones={
 'campina_cordoba':[(2,[(0,0),(.48,0),(.42,.13),(.28,.22),(0,.28)],'northwestern lowland/valley context'),
                     (3,[(.83,0),(1,0),(1,.72),(.90,.58),(.80,.35)],'eastern structural/steeper terrain unresolved')],
 'campina_guadalete':[(2,[(0,0),(.65,0),(.57,.23),(.31,.30),(.30,.50),(0,.55)],'northwestern lowland context'),
                       (2,[(.29,.53),(.46,.49),(.65,.43),(1,.43),(1,.60),(.65,.58),(.44,.68),(.29,.74)],'valley and modified floodplain context'),
                       (3,[(.70,0),(1,0),(1,.32),(.76,.29)],'northeastern structural/steeper terrain unresolved'),
                       (3,[(.04,.50),(.24,.48),(.30,.62),(.22,.68),(.06,.67)],'table-like relief requires local geological check')]
}
works={
 'campina_cordoba':[(.82,0,1,.28,'northeastern settlement/works mosaic'),(.45,.2625,.5667,.375,'central town and industry'),
                     (.35,.6125,.44,.675,'river settlement/works'),(.2733,.60,.3267,.625,'panel-like works'),(.67,.76,.91,.91,'southern settlement/works uncertainty')],
 'campina_guadalete':[(0,.50,.26,.76,'Jerez urban/works context'),(.24,.46,.42,.58,'airport/transport context'),
                       (0,.11,.08,.23,'western settlement fringe'),(.30,.17,.44,.26,'northern town/works'),(.22,0,.38,.10,'northern settlement fringe'),
                       (.73,.60,.90,.66,'panel-like works')]
}
feature_records=[]
for path,key in [('spain_review_features_20261111/out/REPORT.json','results'),('spain_review_context_finish_20261111/out/REPORT.json','road_results'),('a1_strip_features_20261112/out/REPORT.json','results')]:
    feature_records+=read(B/path).get(key,[])
south=read(B/'a1_gap_strips_20261111/out/REPORT.json')['sources'];caches=read(B/'a1_strip_screen_20261112/out/REPORT.json')['results']
for r in sources:
    name=r['id']
    if name not in zones:continue
    p=bound(r)
    with np.load(p) as f:old={k:f[k] for k in f.files}
    sr=next(x for x in south if x['id']==name);sp=R/sr['dem_path'];assert sha(sp)==sr['dem_sha256']
    cr=next(x for x in caches if x['source']==name and x['kind']=='south');cp=R/cr['cache'];assert sha(cp)==cr['cache_sha256']
    t=Affine(*r['transform'][:6])*Affine.translation(-400,0);shape=(1600,2000)
    z=np.zeros(shape,old['height_m'].dtype);valid=np.zeros(shape,bool);photo=np.zeros((*shape,3),np.uint8);coverage=np.zeros(shape,bool);historic=np.zeros(shape,bool)
    z[:,400:1600]=old['height_m'];valid[:,400:1600]=old['valid'];photo[:,400:1600]=old['photo'];coverage[:,400:1600]=old['image_coverage'];historic[:,400:1600]=old['historical_fit_mask']
    with rasterio.open(sp) as ds:
        a=ds.read(1);v=ds.read_masks(1)>0;assert ds.transform==t*Affine.translation(0,1196)
        assert np.array_equal(z[1196:,400:1600],a[:,400:1600])
        z[1196:]=a;valid[1196:]=v
    with np.load(cp) as f:photo[1196:]=f['photo'];coverage[1196:]=f['coverage']
    # No unobserved northern wings are manufactured. Southern wings are
    # already acquired and inspected managed landscape context, not new A1.
    roles=np.zeros(shape,np.uint8);roles[valid]=4;roles[:,400:1600]=np.where(valid[:,400:1600],1,0)
    zone_features=[]
    for code,points,reason in zones[name]:
        geometry=poly(points,t,400);m=rasterize([(geometry,1)],out_shape=shape,transform=t).astype(bool)&valid
        roles[m]=code;zone_features.append(dict(type='Feature',geometry=geometry,properties=dict(role=code,reason=reason,standing='provisional visual interpretation')))
    manual=np.zeros(shape,bool);manual_features=[]
    for *box,reason in works[name]:
        geometry=poly(rectangle(box),t,400);manual|=rasterize([(geometry,1)],out_shape=shape,transform=t,all_touched=True).astype(bool)
        manual_features.append(dict(type='Feature',geometry=geometry,properties=dict(reason=reason,standing='conservative review hold')))
    masks={};used=[]
    for collection in ('standingwater','wetland','roadlink'):
        geometries=[];seen=set()
        for f in feature_records:
            if f.get('source')!=name or f.get('collection')!=collection or not f.get('path'):continue
            q=bound(f)
            if str(q) in seen:continue
            seen.add(str(q));used.append(dict(collection=collection,**ident(q),complete=f.get('complete',False)))
            geometries.extend((transform_geom(4326,25830,x['geometry']),1) for x in read(q)['features'] if x.get('geometry'))
        masks[collection]=rasterize(geometries,out_shape=shape,transform=t,all_touched=True,dtype='uint8').astype(bool) if geometries else np.zeros(shape,bool)
    masks['manual']=manual;masks['nonpositive']=valid&(z<=0);masks['missing_image']=valid&~coverage
    hold=buf(masks['standingwater']|masks['wetland']|masks['nonpositive'],150)|buf(masks['roadlink']|manual,100)|masks['missing_image']
    # Geomorphic labels do not alter quality flags. The band is interpretive,
    # so it is counted separately, not declared invalid elevation data.
    boundary=np.zeros(shape,bool)
    boundary[1:]|=(roles[1:]!=roles[:-1])&(roles[1:]!=0)&(roles[:-1]!=0)
    boundary[:,1:]|=(roles[:,1:]!=roles[:,:-1])&(roles[:,1:]!=0)&(roles[:,:-1]!=0)
    uncertain_boundary=buf(boundary,150)&valid
    candidate=valid&coverage&~hold
    path=O/(name+'.npz');np.savez_compressed(path,height_m=z,valid=valid,photo=photo,image_coverage=coverage,
        role=roles,quality_hold=hold&valid,candidate_landscape=candidate,role_boundary_uncertain=uncertain_boundary,historical_mask=historic,**masks)
    gp=O/(name+'_interpretation.geojson');gp.write_text(json.dumps(dict(type='FeatureCollection',crs=dict(type='name',properties=dict(name='EPSG:25830')),features=zone_features+manual_features),indent=2)+'\n',encoding='utf-8')
    gy,gx=np.gradient(z.astype(float),25);slope=np.degrees(np.arctan(np.hypot(gx,gy)));safe=binary_erosion(valid,np.ones((3,3),bool))
    role_stats={}
    for code in range(1,5):
        m=candidate&(roles==code)&safe
        role_stats[str(code)]=dict(candidate_km2=int((candidate&(roles==code)).sum())/1600,
            elevation_p05_p50_p95_m=np.percentile(z[m],[5,50,95]).tolist() if m.any() else [],
            slope_p05_p50_p95_deg=np.percentile(slope[m],[5,50,95]).tolist() if m.any() else [])
    rows.append(dict(id=name,package=ident(path),interpretation=ident(gp),inputs=[ident(p),ident(sp),ident(cp)],features=used,
        transform=list(t),crs='EPSG:25830',shape=list(shape),numeric_km2=int(valid.sum())/1600,
        candidate_landscape_km2=int(candidate.sum())/1600,quality_hold_km2=int((hold&valid).sum())/1600,
        boundary_uncertain_km2=int(uncertain_boundary.sum())/1600,role_stats=role_stats,
        source_region='Campina de Cordoba' if name.endswith('cordoba') else 'Campina de Jerez / Guadalete',parent_region='Andalusian sedimentary campinas',
        representative_sample_status='PROPOSED_ROLES_NOT_QUALIFIED',new_admission_km2=0,
        limitations=['Managed agricultural landscape; no pristine process-rate inference.','Positive feature holds, road catalogues incomplete; absence of a mask is not proof of no works.',
          'Broad role boundaries are visual interpretations with 150 m uncertainty band, not exact geology contacts.','Historical ambiguity cuts remain historical; their relaxing for context is not source admission.',
          'Southern wings are mixed context, not additional distinct samples.','Local absolute accuracy and local datum realization remain unmeasured.']))
    print(name,rows[-1]['numeric_km2'],rows[-1]['candidate_landscape_km2'],flush=True)
# Modern Southland imagery is separately registered onto the unchanged source
# frame. Original height array remains bit-exact; no terrain mosaic is created.
r=sources[0];impath=B/'ri12r2/out/REPORT.json';im=read(impath)['image'];raw=np.asarray(Image.open(bound(im)).convert('RGBA'))
with np.load(bound(r)) as f:old={k:f[k] for k in f.files}
dest=np.zeros((2000,2000,4),np.uint8)
for c in range(4):reproject(raw[:,:,c],dest[:,:,c],src_transform=Affine(*im['transform'][:6]),src_crs=2193,
    dst_transform=Affine(*r['transform'][:6]),dst_crs=r['crs_wkt'],resampling=Resampling.nearest,num_threads=1)
p=O/'nz_southland_modern.npz';np.savez_compressed(p,photo=dest[:,:,:3],image_coverage=dest[:,:,3]==255)
modern=dict(id=r['id'],package=ident(p),inputs=[ident(impath),dict(path=im['path'],sha256=im['sha256'])],
    source_package=ident(R/r['path']),registered_opaque_km2=int((dest[:,:,3]==255).sum())/1600,crs_wkt=r['crs_wkt'],transform=r['transform'],dates=im['dates'],
    status='IMAGERY_GAP_RESOLVED_PENDING_REGISTRATION_CHECK',native_spacing_m=.25,delivered_spacing_m=im['delivered_spacing_m'],registered_spacing_m=25)
(O/'REPORT.json').write_text(json.dumps(dict(sources=rows,southland=modern,role_legend={'0':'missing source','1':'rolling managed terrain candidate','2':'lowland/valley context','3':'structural/steeper terrain unresolved','4':'mixed southern context'},new_admission_km2=0,layouts=0),indent=2)+'\n',encoding='utf-8')
