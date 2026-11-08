"""Read-only downstream carve-dependency measurement, never a carved field.
REUSE CHECK: retained tributary native support/downstream context, geometry3,
E4 native raw receivers and accepted fine graph. No corridor width assumed.
"""
import os,json,hashlib
from pathlib import Path
import numpy as np
from numba import njit
import cearoi_erosion_v4 as E
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'transition_receiving_profile_20261102';work=ev/'_w_transition_receiving_profile_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
cfg=read(ev/'transition_retry_profile_20261102/profile.json');q=read(cfg['qualification']);parent=ev/'tributary_inventory_20261031_v3';pr=read(parent/'TRIBUTARY.json');assert sha(parent/'native_support.npz')==pr['payload_sha256']
with np.load(parent/'native_support.npz') as d:a={k:d[k] for k in d.files}
with np.load(ev/'transition_projection_20261102/projection.npz') as d:placed=d['proposal']
with np.load(cfg['source']) as d:base=d['baseline_m'];valid=d['valid']
with np.load(cfg['guard']) as d:receivers=d['receivers']
z=a['height'];h,w=z.shape;oy,ox=map(int,a['origin_yx']);g=G.sheet_geom('lp');fine=G.sheet_geom('lp',frame=q['frame'])
metric=g.geom_grid(np.arange(h)+oy,np.arange(w)+ox)
r,_=njit(cache=False)(E.steepest_receivers.py_func)(z.astype(float).ravel(),np.zeros(z.size,bool),*[metric[k].ravel() for k in ('gyy','gxy','gyx','gxx')],h,w,False)
records=[];audit=read(ev/'transition_retry_audit_20261102/BOUNDS.json')
for ident in ('campina_cordoba','nebraska_loess'):
 row=next(x for x in audit['comparisons'] if x['id']==ident);p=row['examples'][0]['cell_yx'];fy,fx=p;datum=float(placed[fy,fx])
 lat,lon=fine.latlon(float(fy),float(fx));ny,nx=g.inverse(lat,lon);sy,sx=int(round(float(ny))),int(round(float(nx)));node=(sy-oy)*w+sx-ox;cut=int(a['cut_yx'][0])*w+int(a['cut_yx'][1]);path=[];seen=set()
 while node!=cut:
  assert 0<=node<z.size and node not in seen;seen.add(node);yy,xx=divmod(node,w);path.append([yy+oy,xx+ox,float(z.ravel()[node])]);node=int(r[node])
 path.extend(pr['downstream_context']);points=np.asarray(path,float);yy=points[:,0];xx=points[:,1]
 # Existing native geometry supplies each physical segment, including the
 # preserved full downstream route outside the local retained native crop.
 la,lo=g.latlon(yy,xx);distance=np.zeros(len(points));radius=G.KM_PER_DEG*180/np.pi if hasattr(G,'KM_PER_DEG') else None
 import cearoi_metric_v1 as M
 radius=M.KM_PER_DEG*180/np.pi
 latr=np.radians(la);dl=np.radians(np.diff(lo));dp=np.diff(latr);arc=2*np.arcsin(np.minimum(1,np.sqrt(np.sin(dp/2)**2+np.cos(latr[:-1])*np.cos(latr[1:])*np.sin(dl/2)**2)))
 distance[1:]=np.cumsum(radius*arc);below=np.flatnonzero(points[:,2]<=datum);assert len(below)
 j=int(below[0]);bb=q['frame']['source_bounds_yxyx'];inside=(yy>=bb[0])&(yy<bb[1])&(xx>=bb[2])&(xx<bb[3])
 first_out=np.flatnonzero(~inside);k=int(first_out[0]) if len(first_out) else None
 records.append(dict(id=ident,fine_low_yx=p,placed_valley_m=datum,native_start_yx=[sy,sx],native_start_height_m=float(points[0,2]),first_below_index=j,first_below_yx=points[j,:2].astype(int).tolist(),first_below_height_m=float(points[j,2]),distance_to_first_below_km=float(distance[j]),first_outside_frame_index=k,distance_to_frame_exit_km=float(distance[k]) if k is not None else None,max_native_profile_above_current_valley_m=float(np.maximum(points[:j+1,2]-datum,0).max()),native_path_yxz=points.tolist(),distance_km=distance.tolist()))
result=dict(status='READ_ONLY_DOWNSTREAM_DEPENDENCY_NOT_CARVE_DESIGN',records=records,source_native_sha256=pr['payload_sha256'],context_receipt_sha256=sha(parent/'TRIBUTARY.json'),accepted_outlet_unchanged=True,layouts=0,terrain_attempts=0,limitations=['Native coarse receiving-profile screening, not a qualified 25m corridor or erosion design.','Horizontal source-to-native registration rounds to the nearest retained native sample.','Distance ends at first existing sample below the current placed valley height, not a proposed zero-slope river.','No width, cross-section, new terrain class, source-bank extension, output allocation or receiving-water change inferred.'])
with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps([{k:v for k,v in r.items() if k not in ('native_path_yxz','distance_km')} for r in records]),flush=True)
