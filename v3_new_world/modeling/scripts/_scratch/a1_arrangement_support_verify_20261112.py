"""Independent necessary-stencil and source-area verification.
REUSE CHECK: inspect v129's exact sampler geometry and the saved registered
masks. Use direct shifted masks and explicit cell polygons rather than the
producer's binary morphology; no target composition or source resampling.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback,itertools
import numpy as np
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
rp=B/'as12/out/REPORT.json';report=read(rp);mp=B/'a1_selection_register_20261112/out/MANIFEST.json';manifest=read(mp)
assert sha(mp)==report['registration_sha256']
minimum=report['minimum_step_m']/25;delta=report['row_shear_bound_m']/25
# Continuous phase proof: rounding places each coordinate within 1/2 source
# pixel of its labelled centre. For every admissible phase and shear, each
# axis neighbour's conservative interpolation rectangle extends past source
# coordinate +/-2 and encloses +/-1 in the transverse axis. Floor(max)+1
# therefore includes the outer +/-3 row/column. Existing 5x5 core admission
# separately supplies the square; neither condition alone is sufficient.
assert -.5+minimum+minimum/2-delta>2
assert -.5+minimum/2-delta>0
outer={(y,x) for y in (-3,3) for x in (-1,0,1)}|{(y,x) for x in (-3,3) for y in (-1,0,1)}
square=set(itertools.product(range(-2,3),repeat=2));offsets=sorted(square|outer)
assert len(offsets)==37
rotations=[np.array(v) for v in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
checks=0
for a,b,px,py,shear,rot in itertools.product((minimum,2.),(minimum,2.),(-.5,0.,.5),(-.5,0.,.5),(-delta,delta),rotations):
    # Affine shear exaggerates the measured row distortion. Read support is
    # reconstructed from the sampler's eight PL corner/midpoint definitions.
    yy,xx=np.indices((7,7));target=np.stack(((xx-3)*a+(yy-3)*shear,-(yy-3)*b),-1)
    mapped=target@rot.T+np.array([20+px,-(20+py)]);mapped=mapped/np.array([1.,-1.]);required=set()
    for y,x in ((3,3),(2,3),(4,3),(3,2),(3,4)):
        v=mapped;centre=v[y,x];rings=np.array([(v[y-1,x-1]+centre)/2,(v[y-1,x]+centre)/2,(v[y-1,x]+v[y,x+1])/2,(v[y,x+1]+centre)/2,(v[y+1,x+1]+centre)/2,(v[y+1,x]+centre)/2,(v[y,x-1]+v[y+1,x])/2,(v[y,x-1]+centre)/2])
        lo=np.floor(np.minimum(centre,rings.min(0))).astype(int);hi=np.floor(np.maximum(centre,rings.max(0))).astype(int)+1
        required.update((sy-20,sx-20) for sy in range(lo[1],hi[1]+1) for sx in range(lo[0],hi[0]+1))
    assert outer<=required;checks+=1
rows=[]
for g,r in zip(manifest['groups'],report['groups'],strict=True):
    assert sha(R/g['payload'])==g['sha256'] and sha(R/r['payload'])==r['sha256']
    with np.load(R/g['payload']) as f:mask=f['eligible']
    h,w=mask.shape;p=np.pad(mask,3);necessary=np.ones(mask.shape,bool)
    for y,x in offsets:necessary&=p[3+y:3+y+h,3+x:3+x+w]
    with np.load(R/r['payload']) as f:np.testing.assert_array_equal(necessary,f['necessary']);saved=f['envelope']
    p=np.pad(necessary,1);envelope=np.zeros(mask.shape,bool)
    for y,x in itertools.product((-1,0,1),repeat=2):envelope|=p[1+y:1+y+h,1+x:1+x+w]
    envelope&=mask;np.testing.assert_array_equal(envelope,saved)
    p=np.pad(envelope,1);edges=sum(int((envelope&~p[1+y:1+y+h,1+x:1+x+w]).sum()) for y,x in ((-1,0),(1,0),(0,-1),(0,1)))
    d=report['row_shear_bound_m'];bound=(int(envelope.sum())*625+edges*(25*d+2*d*d))/1e6
    assert bound==r['full_accepted_mask']['optimistic_single_use_upper_km2']
    rows.append(dict(group=g['group_index'],source=g['source_id'],necessary_cells=int(necessary.sum()),envelope_cells=int(envelope.sum()),exposed_edges=edges,upper_km2=bound))
support=B/'unit1_50m_support_20261111/out';receipt=read(support/'READBACK.json');assert sha(support/'read_support.npz')==receipt['payload_sha256']
# Use the saved native metric recipe to calculate the actual footprint area.
import cearoi_s12_sheet_geom_v3 as G
g=G.sheet_geom('lp',frame=receipt['frame']);h,w=receipt['frame']['H'],receipt['frame']['W'];lat,_=g.latlon(np.arange(h),np.zeros(h));dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000;dy=float(np.max(np.asarray(dy)))*1000
with np.load(support/'read_support.npz') as f:locator=f['native_basin_locator']
assert not locator[[0,-1]].any();area=float(np.sum(locator.sum(1)*dx*dy)/1e6)
# The PL cell polygon used by the integrator has this exactly derived area;
# shear cancels from the shoelace sum. Verify with actual polygon vertices.
width=.75*dx[1:-1]+.125*(dx[:-2]+dx[2:]);polygon_area=float(np.sum(locator[1:-1].sum(1)*width*dy)/1e6)
for y in (1,h//2,h-2):
    vertices=np.array([[-dx[y-1]/2,dy/2],[0,dy/2],[dx[y]/2,dy/2],[dx[y]/2,0],[dx[y+1]/2,-dy/2],[0,-dy/2],[-dx[y]/2,-dy/2],[-dx[y]/2,0]])
    poly=abs(np.sum(vertices[:,0]*np.roll(vertices[:,1],-1)-vertices[:,1]*np.roll(vertices[:,0],-1)))/2
    assert abs(poly-width[y-1]*dy)<1e-9
upper=sum(r['upper_km2'] for r in rows);assert upper<min(area,polygon_area,7774)
result=dict(passed=True,status='CURRENT_UNIT_SCALE_QUARTER_TURN_PATH_CANNOT_COVER_UNIT_WITHOUT_REUSE',support_report_sha256=sha(rp),continuous_phase_inequalities_verified=True,endpoint_geometry_cases=checks,rows=rows,optimistic_source_upper_km2=upper,planning_requirement_km2=7774,minimum_planning_shortfall_km2=7774-upper,locator_area_km2=area,exact_sampler_polygon_locator_area_km2=polygon_area,minimum_locator_shortfall_km2=polygon_area-upper,layouts=0,terrain_attempts=0,limitations=['This proves a current-path shortage even if all complete-core, source-overlap and arrangement losses were waived.','It does not assert a universal impossibility for qualified nonrigid physical adaptation or a separately changed sampling method.','No excluded height, additional source, horizontal expansion or reduced basin is authorized by this result.'])
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
