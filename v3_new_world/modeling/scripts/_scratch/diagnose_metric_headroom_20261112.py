"""Read-only receiving-headroom diagnostic; no noise or terrain generation."""
from pathlib import Path
import argparse, hashlib, json, time
import numpy as np
import l3_plains_stage_v138 as P
import cearoi_metric_v1 as M
from world_model.district_carver import condition_targets

R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
a.out.mkdir(exist_ok=False);started=time.perf_counter()
profile_path=B/'mri12/prepare_r2/out/PROFILE.json';profile=read(profile_path)
assert sha(profile_path)=='3599509901cfff4f86b95ebe63683b6b6b676a6eb65a1ff7023b4a393d7c3037'
controls_path=profile_path.with_name('CONTROLS.npz');assert sha(controls_path)==profile['controls_sha256']
source=R/profile['inputs']['support']['path'];assert sha(source)==profile['inputs']['support']['sha256']
for rel,digest in profile['code'].items():assert sha(R/rel)==digest
measurement=B/'dqi12/measure_r1/out/DESCRIPTORS.json'
assert sha(measurement)=='efd299d723bdf5d0c585c4c94fa23f291a5fe7ad0c0dd821b6298a35bac4530d'
targets,conditioning=condition_targets(read(measurement),20261112)
with np.load(source,allow_pickle=False) as f:z=f['baseline_m']
with np.load(controls_path,allow_pickle=False) as f:
    context=f['context_fixed'];authored=f['authored_fixed'];ports=f['outlets']
fixed=context|authored;free=~fixed;frame=profile['metric_frame']
y,x=np.nonzero(~context);y0,y1,x0,x1=map(int,(y.min(),y.max(),x.min(),x.max()));del y,x
rectangle=np.zeros(z.shape,bool);rectangle[y0:y1+1,x0:x1+1]=True
assert np.array_equal(rectangle,~context);del rectangle
sub=dict(frame,H=y1-y0+3,W=x1-x0+3,lat_n=frame['lat_n']-(y0-1)*frame['dlat_deg'],lon_w=frame['lon_w']+(x0-1)*frame['dlon_deg'])
distance=np.zeros(z.shape,float)
distance[y0:y1+1,x0:x1+1]=P.district_boundary_distance(sub)[1:-1,1:-1]
g,metric=P.district_latlon_geometry(frame,z.shape)
ay,ax=np.nonzero(authored);assert len(ay)==1
anchor_lat,anchor_lon=g.latlon(ay[0],ax[0])
for start in range(0,z.shape[0],64):
    ys=np.arange(start,min(start+64,z.shape[0]))[:,None]
    lat,lon=g.latlon(ys,np.arange(z.shape[1])[None,:])
    distance[start:start+len(ys)]=np.minimum(distance[start:start+len(ys)],M.gc_km(lat,lon,anchor_lat,anchor_lon)*1000.)
taper=P.smoothstep(np.clip(distance/1000.,0,1));del distance
ulp=float(np.spacing(np.float32(np.max(np.abs(z)))))
guide=np.where(fixed,z.astype(float),-np.inf)
floor=np.asarray(P.E5.fill_epsilon(guide,ports,4*ulp,np.hypot(P.E5.D8_DY,P.E5.D8_DX).astype(float),False)).reshape(z.shape)
del guide
planned=.55*targets['relief_1km_mw_m']*taper
available=z.astype(float)-floor-planned-8*ulp
conflict=fixed&(floor!=z);bad=free&(available<=0)
def stats(values):
    return dict(zip(('min','p01','p05','median','p95','max'),map(float,np.quantile(values,[0,.01,.05,.5,.95,1]))))
def examples(mask):
    yy,xx=np.nonzero(mask);out=[]
    for y,x in zip(yy[:12],xx[:12]):
        lat,lon=g.latlon(int(y),int(x))
        out.append(dict(y=int(y),x=int(x),latitude=float(lat),longitude=float(lon),height_m=float(z[y,x]),floor_m=float(floor[y,x]),planned_cut_m=float(planned[y,x]),available_m=float(available[y,x]),authored=bool(authored[y,x])))
    return out
report=dict(schema='metric-initialization-headroom-v1',profile_sha256=sha(profile_path),controls_sha256=sha(controls_path),source_sha256=sha(source),measurement_sha256=sha(measurement),seed=20261112,targets=targets,
    context_free_rectangle_yxyx=[y0,y1,x0,x1],metric_taper_m=1000.,numerical_drop_m=4*ulp,numerical_reserve_m=8*ulp,
    fixed_cells=int(fixed.sum()),fixed_floor_conflicts=int(conflict.sum()),authored_floor_conflicts=int((conflict&authored).sum()),context_floor_conflicts=int((conflict&context).sum()),fixed_examples=examples(conflict),
    free_cells=int(free.sum()),insufficient_headroom_cells=int(bad.sum()),insufficient_headroom_area_km2=float(metric['area_km2'][bad].sum()),headroom_examples=examples(bad),
    available_headroom_m=stats(available[free]),pre_incision_headroom_m=stats((z-floor)[free]),planned_incision_m=stats(planned[free]),
    initializer_precondition_pass=not bool(conflict.any() or bad.any()),floor_is_terrain=False,terrain_generated=False,source_mutated=False,
    floor_method='existing epsilon minimax receiving envelope; numerical pixel-edge reserve, not physical terrain',
    code={p:sha(R/p) for p in ('v3_new_world/modeling/scripts/_scratch/diagnose_metric_headroom_20261112.py','v3_new_world/modeling/scripts/l3_plains_stage_v138.py','ChatGPT/world_model/district_carver.py')},worker_seconds=time.perf_counter()-started)
assert sha(source)==profile['inputs']['support']['sha256'] and sha(controls_path)==profile['controls_sha256']
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:report[k] for k in ('initializer_precondition_pass','fixed_floor_conflicts','authored_floor_conflicts','insufficient_headroom_cells','available_headroom_m','worker_seconds')},indent=2))
