"""Recover all retained Spanish context and review Southland roles/works.
REUSE CHECK: exact retained rasters/caches, saved exclusion masks, verified
Southland imagery, council feature queries. No elevation interpolation.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy.ndimage import distance_transform_edt,binary_erosion
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
def ident(p):return dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def bound(row,path='path',digest='sha256'):
 p=R/row[path];assert sha(p)==row[digest];return p
def load(p):
 with np.load(p) as f:return {k:f[k] for k in f.files}
def buf(a,m):return distance_transform_edt(~a,sampling=25)<=m if a.any() else np.zeros(a.shape,bool)
def polygon(points,t,w,h):return dict(type='Polygon',coordinates=[[list(t*(x*w,y*h)) for x,y in points+[points[0]]]])
def area(m):return int(m.sum())/1600
rows=[]
prior=read(B/'rr12/out/REPORT.json')['sources']
strips=read(B/'a1_strip_masks_final_20261112/out/REPORT.json')['results']
for old in prior:
 p=bound(old['package']);a=load(p);t0=Affine(*old['transform'][:6]);parts=[]
 for r in strips:
  if r['source']!=old['id']:continue
  gp=bound(r,'grid_path','grid_sha256');cp=bound(r,'cache','cache_sha256');mp=bound(r,'masks','masks_sha256')
  with rasterio.open(gp) as ds:z=ds.read(1);v=ds.read_masks(1)>0;t=ds.transform;assert ds.crs.to_epsg()==25830
  cache=load(cp);mask=load(mp)
  parts.append(dict(row=r,z=z,valid=v,t=t,photo=cache['photo'],coverage=cache['coverage'],keep=mask['proposed_addition'],inputs=[ident(gp),ident(cp),ident(mp)]))
 west=min([t0.c]+[d['t'].c for d in parts]);north=max([t0.f]+[d['t'].f for d in parts])
 east=max([t0.c+a['valid'].shape[1]*25]+[d['t'].c+d['z'].shape[1]*25 for d in parts])
 south=min([t0.f-a['valid'].shape[0]*25]+[d['t'].f-d['z'].shape[0]*25 for d in parts])
 t=Affine(25,0,west,0,-25,north);shape=(round((north-south)/25),round((east-west)/25))
 z=np.zeros(shape,a['height_m'].dtype);valid=np.zeros(shape,bool);photo=np.zeros((*shape,3),np.uint8)
 coverage=np.zeros(shape,bool);candidate=np.zeros(shape,bool);role=np.zeros(shape,np.uint8);previous=np.zeros(shape,bool)
 prior_hold=np.zeros(shape,bool);historic=np.zeros(shape,bool);input_rows=[]
 def target(tt,ss):
  fx=(tt.c-west)/25;fy=(north-tt.f)/25;ix,iy=round(fx),round(fy)
  assert abs(fx-ix)<1e-9 and abs(fy-iy)<1e-9 and tt.a==25 and tt.e==-25 and tt.b==tt.d==0
  return np.s_[iy:iy+ss[0],ix:ix+ss[1]],iy,ix
 sl,oy,ox=target(t0,a['valid'].shape)
 z[sl]=a['height_m'];valid[sl]=a['valid'];photo[sl]=a['photo'];coverage[sl]=a['image_coverage']
 candidate[sl]=a['candidate_landscape'];role[sl]=a['role'];previous[sl]=a['valid'];prior_hold[sl]=a['quality_hold'];historic[sl]=a['historical_mask']
 for d in parts:
  sl,iy,ix=target(d['t'],d['z'].shape);overlap=valid[sl]&d['valid'];assert np.array_equal(z[sl][overlap],d['z'][overlap])
  fresh=d['valid']&~valid[sl];z[sl][fresh]=d['z'][fresh];photo[sl][fresh]=d['photo'][fresh]
  coverage[sl][fresh]=d['coverage'][fresh];role[sl][fresh]=4;candidate[sl][fresh]=d['keep'][fresh]&d['coverage'][fresh]
  valid[sl]|=d['valid'];historic[sl]|=d['keep']
  input_rows.append(dict(id=d['row']['id'],offset_yx=[iy,ix],shape=list(d['z'].shape),inputs=d['inputs'],
    overlap_cells_verified=int(overlap.sum()),new_observed_km2=area(fresh),new_candidate_km2=area(fresh&d['keep']&d['coverage']),
    mask_key='proposed_addition'))
 assert not np.any(candidate&~(valid&coverage)) and not np.any(candidate&prior_hold)
 path=O/(old['id']+'.npz');np.savez_compressed(path,height_m=z,valid=valid,photo=photo,image_coverage=coverage,
  candidate_landscape=candidate,role=role,previous_observed=previous,prior_quality_hold=prior_hold,
  review_hold=valid&~candidate,historical_fit_mask=historic)
 row=dict(id=old['id'],package=ident(path),prior=old['package'],prior_offset_yx=[oy,ox],strips=input_rows,
  transform=list(t),crs='EPSG:25830',shape=list(shape),numeric_km2=area(valid),image_supported_km2=area(valid&coverage),
  candidate_landscape_km2=area(candidate),prior_candidate_km2=old['candidate_landscape_km2'],
  added_candidate_km2=area(candidate&~previous),held_km2=area(valid&~candidate),
  roles_km2={str(k):area(candidate&(role==k)) for k in range(1,5)},
  qualification_status='REVIEW_REQUIRED',new_distinct_samples=0,new_admission_km2=0)
 rows.append(row);print(old['id'],row['numeric_km2'],row['candidate_landscape_km2'],flush=True)

src=read(B/'lc12/out/REPORT.json')['sources'][0];sp=bound(src);a=load(sp)
dr=read(B/'rd12/out/REPORT.json');ip=bound(dr['package']);im=load(ip);assert im['image_coverage'].all()
z=a['height_m'];valid=a['valid'];t=Affine(*src['transform'][:6]);shape=z.shape
# Coarse visual interpretation of the observed relief. No slope threshold is
# substituted for geomorphology. A 250 m uncertainty band accompanies boundaries.
zones=[(1,[(.31,.65),(.46,.66),(.57,.69),(.70,.67),(.81,.70),(.87,.76),(.84,1),(.30,1),(.30,.86),(.24,.80)],'rolling southern apron candidate'),
 (3,[(.25,0),(.40,0),(.44,.12),(.63,.21),(.77,.22),(.91,.32),(.97,.53),(.95,.64),(.84,.71),(.72,.72),(.62,.69),(.52,.74),(.37,.72),(.25,.61),(.19,.49),(.22,.32),(.18,.19)],'Hokonui structural hills, neighboring context'),
 (3,[(0,.17),(.06,.18),(.08,.31),(.06,.47),(0,.51)],'western scarped/isolated hill context'),
 (3,[(.90,0),(1,0),(1,.12),(.91,.08)],'northeastern hill context')]
role=np.full(shape,2,np.uint8);role[~valid]=0;features=[]
for code,points,reason in zones:
 geom=polygon(points,t,shape[1],shape[0]);m=rasterize([(geom,1)],out_shape=shape,transform=t).astype(bool)&valid;role[m]=code
 features.append(dict(type='Feature',geometry=geom,properties=dict(role=code,reason=reason,status='visual interpretation')))
fr=read(B/'rf12/out/REPORT.json');masks={};bindings=[]
for r in fr['layers']:
 rr=r['feature_request']
 if 'path' not in rr:continue
 p=bound(rr);q=read(p);geoms=[(transform_geom(4326,src['crs_wkt'],f['geometry']),1) for f in q.get('features',[]) if f.get('geometry')]
 masks[r['name']]=rasterize(geoms,out_shape=shape,transform=t,all_touched=True,dtype='uint8').astype(bool) if geoms else np.zeros(shape,bool)
 bindings.append(dict(name=r['name'],input=ident(p),query_complete=r['query_complete'],count=r.get('count')))
# Conservative holds for visible worked ground; town markers receive an
# explicit screening radius, not a claimed surveyed urban boundary.
works=[(.49,.59,.54,.64,'bright quarry/works at forest margin'),(.08,.54,.13,.61,'Winton settlement and works context')]
manual=np.zeros(shape,bool)
for x0,y0,x1,y1,reason in works:
 geom=polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],t,shape[1],shape[0]);manual|=rasterize([(geom,1)],out_shape=shape,transform=t,all_touched=True).astype(bool)
 features.append(dict(type='Feature',geometry=geom,properties=dict(reason=reason,status='manual review hold')))
get=lambda k:masks.get(k,np.zeros(shape,bool))
holds=dict(transport_100m=buf(get('roads')|get('highways'),100),river_150m=buf(get('river_polygons')|get('lakes'),150),
 engineering_100m=buf(get('drainage_network')|get('flood_protection')|manual,100),town_screen_500m=buf(get('towns'),500))
hold=np.logical_or.reduce(list(holds.values()));candidate=valid&im['image_coverage']&~hold
boundary=np.zeros(shape,bool);boundary[1:]|=role[1:]!=role[:-1];boundary[:,1:]|=role[:,1:]!=role[:,:-1]
uncertain=buf(boundary,250)&valid
path=O/'southland_roles.npz';np.savez_compressed(path,role=role,quality_hold=hold&valid,candidate_landscape=candidate,
 role_boundary_uncertain=uncertain,manual=manual,**masks,**holds)
gp=O/'southland_interpretation.geojson';gp.write_text(json.dumps(dict(type='FeatureCollection',crs=dict(type='name',properties=dict(name=src['crs_wkt'])),features=features),indent=2)+'\n',encoding='utf-8')
gy,gx=np.gradient(z.astype(float),25);slope=np.degrees(np.arctan(np.hypot(gx,gy)));safe=binary_erosion(valid,np.ones((3,3),bool))
stats={}
for k in (1,2,3):
 m=candidate&(role==k)&safe
 stats[str(k)]=dict(candidate_km2=area(candidate&(role==k)),elevation_p05_p50_p95_m=np.percentile(z[m],[5,50,95]).tolist(),slope_p05_p50_p95_deg=np.percentile(slope[m],[5,50,95]).tolist())
nz=dict(id='nz_southland_downs',package=ident(path),source=ident(sp),imagery=ident(ip),interpretation=ident(gp),features=bindings,
 transform=src['transform'],crs_wkt=src['crs_wkt'],numeric_km2=area(valid),candidate_landscape_km2=area(candidate),
 held_km2=area(hold&valid),boundary_uncertain_km2=area(uncertain),roles=stats,
 qualification_status='REVIEW_REQUIRED',new_admission_km2=0)
report=dict(spanish=rows,southland=nz,layouts=0,new_admission_km2=0,new_qualified_examples=0,
 limits=['Role boundaries are provisional, not exact geological contacts.','Known work buffers are conservative screens, not calibrated physical widths.',
 'Complete council queries do not establish a complete inventory of small works or ponds.','New Spanish context retains its existing conservative mask; prior candidate/hold cells never relax.',
 'Source heights and previous imagery pixels are retained exactly.','Landscapes include natural neighbors; context area is not all A1.'])
(O/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print('Southland',nz['candidate_landscape_km2'],stats,flush=True)
