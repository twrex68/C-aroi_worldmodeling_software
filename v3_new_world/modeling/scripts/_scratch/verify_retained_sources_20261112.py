"""Independent saved-source coordinates and discrete convolution hold oracle.
Does not import the package producer or its distance-transform implementation.
"""
from pathlib import Path
from decimal import Decimal
import argparse,hashlib,json,sys,traceback
import numpy as np
import rasterio
from scipy.signal import fftconvolve
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
def bound(r):p=R/r['path'];assert sha(p)==r['sha256'];return p
def load(p):
 with np.load(p) as f:return {k:f[k] for k in f.files}
def count(value):return int(Decimal(str(value))*1600)
rp=B/'rs12/out/REPORT.json';report=read(rp);prior=read(B/'rr12/out/REPORT.json')['sources'];results=[]
for row in report['spanish']:
 a=load(bound(row['package']));old=next(x for x in prior if x['id']==row['id']);b=load(bound(row['prior']))
 t=row['transform'];yy,xx=np.indices(a['valid'].shape);x=t[2]+(xx+.5)*25;y=t[5]-(yy+.5)*25
 seen=np.zeros(a['valid'].shape,bool);expected=np.zeros_like(seen);expected_role=np.zeros_like(a['role']);checked=0
 def inspect(z,v,photo,coverage,keep,roles,st):
  nonlocal_placeholder=None
  sy=np.floor((st[5]-y)/25).astype(int);sx=np.floor((x-st[2])/25).astype(int)
  inside=(sy>=0)&(sx>=0)&(sy<z.shape[0])&(sx<z.shape[1]);oy,ox=np.where(inside);iy,ix=sy[inside],sx[inside]
  good=v[iy,ix];oy,ox,iy,ix=oy[good],ox[good],iy[good],ix[good]
  assert np.array_equal(a['height_m'][oy,ox],z[iy,ix])
  fresh=~seen[oy,ox];fy,fx,iy,ix=oy[fresh],ox[fresh],iy[fresh],ix[fresh]
  assert np.array_equal(a['photo'][fy,fx],photo[iy,ix]) and np.array_equal(a['image_coverage'][fy,fx],coverage[iy,ix])
  expected[fy,fx]=keep[iy,ix]&coverage[iy,ix];expected_role[fy,fx]=roles[iy,ix]
  seen[oy,ox]=True;return len(oy)
 checked+=inspect(b['height_m'],b['valid'],b['photo'],b['image_coverage'],b['candidate_landscape'],b['role'],old['transform'])
 for strip in row['strips']:
  gp,cp,mp=[bound(p) for p in strip['inputs']]
  with rasterio.open(gp) as ds:z=ds.read(1);v=ds.read_masks(1)>0;st=list(ds.transform)
  c=load(cp);m=load(mp)
  checked+=inspect(z,v,c['photo'],c['coverage'],m['proposed_addition'],np.full(z.shape,4,np.uint8),st)
 assert np.array_equal(seen,a['valid']) and np.array_equal(expected,a['candidate_landscape'])
 assert np.array_equal(expected_role,a['role'])
 assert not np.any(a['candidate_landscape']&a['prior_quality_hold'])
 assert np.array_equal(a['review_hold'],a['valid']&~a['candidate_landscape'])
 assert a['valid'].sum()==count(row['numeric_km2']) and expected.sum()==count(row['candidate_landscape_km2'])
 results.append(dict(id=row['id'],all_source_cell_visits_verified=checked,unique_observed_cells=int(seen.sum()),
  exact_source_images_and_priority=True,prior_holds_preserved=True,candidate_cells=int(expected.sum())))
nz=report['southland'];a=load(bound(nz['package']));src=load(bound(nz['source']));im=load(bound(nz['imagery']))
def disk(a,metres):
 n=metres//25;yy,xx=np.mgrid[-n:n+1,-n:n+1];kernel=(xx*xx+yy*yy)<=n*n
 return fftconvolve(a.astype(float),kernel.astype(float),mode='same')>.5
get=lambda k:a.get(k,np.zeros(src['valid'].shape,bool))
expected=dict(transport_100m=disk(get('roads')|get('highways'),100),river_150m=disk(get('river_polygons')|get('lakes'),150),
 engineering_100m=disk(get('drainage_network')|get('flood_protection')|get('manual'),100),town_screen_500m=disk(get('towns'),500))
for k,m in expected.items():assert np.array_equal(m,a[k]),k
hold=np.logical_or.reduce(list(expected.values()))&src['valid'];candidate=src['valid']&im['image_coverage']&~hold
assert np.array_equal(hold,a['quality_hold']) and np.array_equal(candidate,a['candidate_landscape'])
assert candidate.sum()==count(nz['candidate_landscape_km2']) and hold.sum()==count(nz['held_km2'])
assert sum(count(v['candidate_km2']) for v in nz['roles'].values())==candidate.sum()
feature_report=read(B/'rf12/out/REPORT.json');complete=[]
for r in feature_report['layers']:
 if not r['query_complete']:continue
 ids=read(bound(r['ids_request']))['objectIds'];features=read(bound(r['feature_request']))['features']
 actual=[f.get('properties',{}).get('OBJECTID',f.get('id')) for f in features]
 assert len(actual)==len(set(actual)) and set(actual)==set(ids)
 complete.append(dict(name=r['name'],count=len(actual)))
out=dict(passed=True,producer_report_sha256=sha(rp),spanish=results,
 southland=dict(hold_oracle='integer-radius disk convolution, threshold at half a cell count',all_cells_verified=candidate.size,
  candidate_cells=int(candidate.sum()),catalogue_queries_verified=complete),scientific_qualification=False,new_admission_km2=0)
(O/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print('Independent retained-source and hold checks passed.',flush=True)
