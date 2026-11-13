"""Independent support and descending-certificate checks on unchanged controls.

The retained floor kernel is recomputed, then checked without trusting its
status: all nonports have descending edges, every fixed value is exact, and
every free cell has positive reserve under an independent spherical taper.
"""
from pathlib import Path
import argparse,hashlib,json,time
import numpy as np
from scipy.spatial import cKDTree
import cearoi_metric_v1 as M
import l3_plains_stage_v139 as P

R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
a.out.mkdir(exist_ok=False);started=time.perf_counter()
record=B/'mip12/diagnose_r1/out/REPORT.json';d=read(record)
profile_path=B/'mri12/prepare_r2/out/PROFILE.json';p=read(profile_path)
assert sha(profile_path)==d['profile_sha256']
control_path=profile_path.with_name('CONTROLS.npz');assert sha(control_path)==d['controls_sha256']
support=R/p['inputs']['support']['path'];assert sha(support)==d['source_sha256']
for rel,digest in d['code'].items():assert sha(R/rel)==digest
with np.load(support,allow_pickle=False) as f:z=f['baseline_m']
with np.load(control_path,allow_pickle=False) as f:authored=f['authored_fixed'];context=f['context_fixed'];ports=f['outlets']
fixed=authored|context;free=~fixed;f=p['metric_frame'];h,w=z.shape
g,_=P.district_latlon_geometry(f,z.shape)
distance=P.district_control_distance(authored,context,f)
taper=P.smoothstep(np.clip(distance/1000.,0,1));del distance
fy,fx=np.nonzero(fixed);la,lo=g.latlon(fy,fx);tree=cKDTree(M.unit_xyz(la,lo));del fy,fx,la,lo
radius=M.KM_PER_DEG*180/np.pi*1000
y0,y1,x0,x1=d['context_free_rectangle_yxyx']
north=f['lat_n']-(y0-.5)*f['dlat_deg'];south=f['lat_n']-(y1+1.5)*f['dlat_deg']
west=f['lon_w']+(x0-.5)*f['dlon_deg'];east=f['lon_w']+(x1+1.5)*f['dlon_deg']
ay,ax=np.nonzero(authored);anchor_lat,anchor_lon=g.latlon(ay[0],ax[0])
checked=0;maximum_error=0.
for start in range(0,h,64):
    rows=np.arange(start,min(start+64,h))[:,None];lat,lon=g.latlon(rows,np.arange(w)[None,:])
    bound=np.broadcast_to(np.radians(np.minimum(north-lat,lat-south))*radius,(len(rows),w)).copy()
    for edge in (west,east):
        bound=np.minimum(bound,radius*np.arcsin(np.abs(np.cos(np.radians(lat))*np.sin(np.radians(lon-edge)))))
    bound=np.minimum(bound,M.gc_km(lat,lon,anchor_lat,anchor_lon)*1000.)
    cy,cx=np.nonzero(free[start:start+len(rows)]&(bound<1000.+1e-5))
    oracle=free[start:start+len(rows)].astype(float)
    chord,_=tree.query(M.unit_xyz(lat[cy,0],lon[0,cx]),workers=1)
    t=np.clip(2*radius*np.arcsin(np.clip(chord/2,0,1))/1000.,0,1)
    oracle[cy,cx]=t*t*(3-2*t)
    error=float(np.max(np.abs(oracle-taper[start:start+len(rows)])))
    maximum_error=max(maximum_error,error);assert error<1e-8
    checked+=oracle.size
del tree
eps=d['numerical_drop_m']
guide=np.where(fixed,z.astype(float),-np.inf)
floor=np.asarray(P.E5.fill_epsilon(guide,ports,eps,np.hypot(P.E5.D8_DY,P.E5.D8_DX).astype(float),False)).reshape(z.shape)
del guide
assert np.isfinite(floor).all() and np.array_equal(floor[fixed],z[fixed])
# A finite graph with a strict lower neighbor at every nonport has no cycle
# and can terminate only at a witnessed port. Free cells additionally retain
# at least the declared numerical edge reserve along some such edge.
has_lower=np.zeros(z.shape,bool);has_reserve=np.zeros(z.shape,bool)
for dy,dx in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
    sy=slice(max(0,-dy),min(h,h-dy));sx=slice(max(0,-dx),min(w,w-dx))
    ty=slice(max(0,dy),min(h,h+dy));tx=slice(max(0,dx),min(w,w+dx))
    difference=floor[sy,sx]-floor[ty,tx]
    has_lower[sy,sx]|=difference>0
    has_reserve[sy,sx]|=difference>=eps*np.hypot(dy,dx)-1e-10
assert np.all(has_lower|ports) and has_reserve[free].all()
available=z-floor-.55*d['targets']['relief_1km_mw_m']*taper-d['numerical_reserve_m']
assert np.all(available[free]>0)
q=np.quantile(available[free],[0,.01,.05,.5,.95,1])
np.testing.assert_allclose(q,list(d['available_headroom_m'].values()),rtol=0,atol=1e-8)
chart_e,chart_n,chart=P.district_metric_chart(f);del chart_e,chart_n
assert sha(support)==d['source_sha256'] and sha(control_path)==d['controls_sha256']
report=dict(passed=True,diagnostic_sha256=sha(record),profile_sha256=sha(profile_path),
    all_cells_checked=checked,maximum_taper_error=maximum_error,all_fixed_exact=True,
    every_nonport_has_strictly_lower_neighbor=True,all_free_cells_have_numerical_reserve=True,
    all_free_cells_have_incision_headroom=True,minimum_headroom_m=float(q[0]),initialization_chart=chart,
    terrain_generated=False,floor_is_terrain=False,large_carver_working_set_established=False,
    worker_seconds=time.perf_counter()-started,
    code={rel:sha(R/rel) for rel in ('v3_new_world/modeling/scripts/_scratch/verify_metric_headroom_20261112.py','v3_new_world/modeling/scripts/l3_plains_stage_v139.py','ChatGPT/world_model/district_descriptors_v4.py')})
(a.out/'VERIFICATION.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,indent=2))
