"""Independent raw-cell and spherical edge checks; temporary analytical data.

REUSE CHECK: the installed v143 constructor is the sole producer. This small
verifier reads its output with direct neighbor/geometry arithmetic rather
than the producer's routing, interval or unit-test helpers. No saved terrain.
"""
import argparse,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
import numpy as np
import l3_plains_stage_v143 as plains
H,W=121,131
radius=10512.07*1000.
latitude=38.
f=dict(H=H,W=W,lat_n=latitude,lon_w=80.,dlat_deg=math.degrees(49./radius),
       dlon_deg=math.degrees(35./(radius*math.cos(math.radians(latitude)))))
y,x=np.mgrid[:H,:W]
base=(300.+.35*(H-1-y)+.015*(x-W/2)**2).astype(np.float32)
authored=np.zeros(base.shape,bool);authored[60,65]=True
context=np.zeros_like(authored);context[[0,-1],:]=True;context[:,[0,-1]]=True
ports=np.zeros_like(authored);ports[-1,:]=True
fixed=authored|context
targets=dict(slope_p50_deg=2.,slope_p90_deg=5.,relief_1km_mw_m=8.,structure_hurst=.6)
construction=dict(max_initial_adjustment_m=10.,max_cut_m=4.,minimum_grade=.005)
final,stages,report=plains.carve_reference_district_feasible(base,authored,context,ports,targets,
    seed=37,enabled=True,metric_frame=f,taper_m=250.,construction=construction)
assert not report['scientific_acceptance'] and not report['conditioning_applied']
fields=dict(initial=stages['initial_m'],carved=stages['carved_m'],final=final)
counts={}
for name,z in fields.items():
    assert np.array_equal(z[fixed],base[fixed])
    # Complete independent raw steepest routing using spherical cell spacing.
    receivers=np.full(z.size,-1,int)
    for row in range(H):
        lat=math.radians(f['lat_n']-(row+.5)*f['dlat_deg'])
        dy=radius*math.radians(f['dlat_deg'])
        dx=radius*math.cos(lat)*math.radians(f['dlon_deg'])
        for col in range(W):
            if ports[row,col]:continue
            best=0.
            for dr in (-1,0,1):
                for dc in (-1,0,1):
                    rr,cc=row+dr,col+dc
                    if (dr==dc==0) or not(0<=rr<H and 0<=cc<W):continue
                    slope=(float(z[row,col])-float(z[rr,cc]))/math.hypot(dr*dy,dc*dx)
                    if slope>best:best=slope;receivers[row*W+col]=rr*W+cc
            assert best>0,(name,row,col)
    reached=ports.ravel().copy()
    for node in np.argsort(z.ravel()):
        if receivers[node]>=0:reached[node]=reached[receivers[node]]
    assert reached.all()
    counts[name]=int(reached.sum())
assert np.all(abs(stages['initial_m'].astype(float)-base)<=10.)
assert np.all(final<=stages['initial_m'])
assert np.all(stages['initial_m'].astype(float)-final<=4.)
witness_counts={}
for name,origin,prefix in (('initial',base,'initial_'),('final',stages['initial_m'],'')):
    z=fields[name];r=stages[prefix+'witness_receiver'].ravel();d=stages[prefix+'witness_drop_m'].ravel();edges=r>=0
    assert np.all(z.ravel()[edges].astype(float)-z.ravel()[r[edges]]>=d[edges])
    ids=np.flatnonzero(edges);row,col=np.divmod(ids,W);rr,cc=np.divmod(r[ids],W)
    dx=radius*np.cos(np.radians(f['lat_n']-(row+.5)*f['dlat_deg']))*math.radians(f['dlon_deg'])
    length=np.hypot((rr-row)*49.,(cc-col)*dx)
    fall=origin.ravel()[ids].astype(float)-origin.ravel()[r[ids]]
    expected=np.where(fall>0,np.minimum(.005*length,.5*fall),.005*length)
    np.testing.assert_allclose(d[ids],expected,rtol=1e-7,atol=0)
    witness_counts[name]=dict(edges=int(edges.sum()),uphill_in_origin=int(np.sum(fall<=0)))
# Independent all-cell nearest fixed-centre great-circle distances and taper.
lat=np.radians(f['lat_n']-(y.ravel()+.5)*f['dlat_deg'])
lon=np.radians(f['lon_w']+(x.ravel()+.5)*f['dlon_deg'])
fy,fx=lat[fixed.ravel()],lon[fixed.ravel()]
distance=np.empty(base.size)
for first in range(0,base.size,256):
    la,ln=lat[first:first+256,None],lon[first:first+256,None]
    hav=np.sin((la-fy)/2)**2+np.cos(la)*np.cos(fy)*np.sin((ln-fx)/2)**2
    distance[first:first+256]=2*radius*np.arcsin(np.sqrt(np.clip(hav,0,1))).min(axis=1)
t=np.clip(distance.reshape(base.shape)/250.,0,1);t=t*t*(3-2*t)
assert np.all(abs(stages['initial_m'].astype(float)-base)<=10*t+1e-7)
assert np.all(stages['initial_m'].astype(float)-final<=4*t+1e-7)
assert np.array_equal(final,stages['carved_m']) and np.all(stages['conditioning_delta_m']==0)
assert np.array_equal(stages['cut_bound_adjustment_m'],final.astype(float)-stages['requested_carved_m'])
result=dict(passed=True,cells=base.size,fixed_cells=int(fixed.sum()),raw_reached=counts,
    witness_checks=witness_counts,grade_formula_independently_checked=True,local_taper_budgets_independently_checked=True,
    maximum_initial_displacement_m=float(np.max(abs(stages['initial_m'].astype(float)-base))),
    maximum_total_cut_m=float(np.max(stages['initial_m'].astype(float)-final)),
    maximum_cut_relaxation_m=report['maximum_cut_relaxation_m'],
    retained_perturbation_rms_ratio=report['retained_perturbation_rms_ratio'],
    stage_sha256={k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in fields.items()},
    saved_terrain=False,source_patches=False,scientific_acceptance=False,real_unit_generated=False)
(a.out/'VERIFY.json').write_text(json.dumps(result,indent=2)+'\n')
