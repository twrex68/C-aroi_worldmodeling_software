"""Grow a dissected body with concurrent uplift, incision and hillslope erosion.

This replaces the failed preformed-massif/Gaussian-valley construction.
Geology supplies spatial process fields; no noise is added to final heights.
Model exposure is provisional construction time, not geological calibration.
"""
import numpy as np
from numba import njit
from scipy.interpolate import PchipInterpolator
from world_model.evidence.fv31.form import noise,ease
from world_model.evidence.tf111.terrain import geology,forest
from world_model.landscape_incision import incise,breach_forest,erode_curvature,relax_banks
from world_model.district_descriptors import _d8_receivers


def topology(z,roots):
    parent,order=forest(z,roots)
    out,_=breach_forest(z,np.ones(z.shape,bool),roots,parent,np.full(z.size,1e-7),order)
    delta=out-z
    return out,dict(raises=int(np.count_nonzero(delta>1e-9)),cuts=int(np.count_nonzero(delta<-1e-9)),
        max_raise_m=float(max(0.,delta.max())),max_cut_m=float(max(0.,-delta.min())))


@njit
def _strict_erosion(old,candidate,fixed,order):
    # Downstream updates are already solved. Bounding against the OLD lower
    # neighbor wrongly vetoes real simultaneous channel deepening. Retain one
    # strictly lower UPDATED neighbor along the old acyclic graph instead.
    ny,nx=old.shape;out=candidate.copy();maximum=0.
    for p in order:
        y,x=p//nx,p%nx
        if fixed[y,x]:out[y,x]=old[y,x];continue
        low=np.inf
        for dy in range(-1,2):
            for dx in range(-1,2):
                yy,xx=y+dy,x+dx
                if (dy or dx) and 0<=yy<ny and 0<=xx<nx and old[yy,xx]<old[y,x]:
                    low=min(low,out[yy,xx])
        if not np.isfinite(low):raise ValueError('Erosion starts at an internal sink')
        corrected=min(old[y,x],max(candidate[y,x],np.nextafter(low,np.inf)))
        maximum=max(maximum,corrected-candidate[y,x]);out[y,x]=corrected
    return out,maximum


def erosion_step(old,candidate,fixed):
    if np.any(candidate[~fixed]>old[~fixed]+1e-9):raise ValueError('Erosion proposal raises terrain')
    return _strict_erosion(old,candidate,fixed,np.argsort(old.ravel(),kind='stable'))


def build(family,core_half=6400.):
    physical_half=core_half+3200.;axis=np.arange(-physical_half,physical_half+1.,50.)
    x,y=np.meshgrid(axis,axis)
    belt,ribs,slabs,edges,ridge,minor,small,fine=geology(x,y)
    front=1200.+800.*noise(y/6500.,np.full_like(y,.4),74)
    tectonic=(.5+.5*np.tanh((front-x)/2200.))**1.7
    ground=250.-.003*x+.0007*y
    raw=ground+tectonic*(12.*(ridge-.5)+6.*(minor-.5)+3.*small+1.2*fine)
    roots=np.zeros(raw.shape,bool);roots[:,-1]=True
    raw[roots]=ground[roots]
    z,start_grade=topology(raw,roots)
    fixed=roots.copy();fixed_height=np.where(fixed,raw,np.nan)
    valid=np.ones((1,)+z.shape,bool);nb=np.full((1,3,3),-1,np.int64);nb[0,1,1]=0
    # Ergodible rock domains and coherent discontinuities change rates, not
    # final image texture or copied Earth geometry.
    rock_mobility=np.exp(1.1*belt+.85*ribs+.48*slabs+.20*edges)
    uplift_structure=np.clip(.8+.18*ridge+.12*minor+.08*small,.45,1.3)
    if family=='sharp_alpine':
        uplift=11.*tectonic*uplift_structure
        mobility=rock_mobility;critical=np.clip(1.35+.4*ribs+.2*slabs,.85,2.)
        exposure=2.6;rounds=240;fraction=.36
    elif family=='canyon_mesa':
        uplift=6.*tectonic*uplift_structure
        mobility=rock_mobility;critical=np.clip(1.1+.3*ribs,.65,1.7)
        exposure=2.2;rounds=240;fraction=.30
    elif family=='hill_plain':
        uplift=1.15*tectonic*uplift_structure
        mobility=rock_mobility;critical=np.clip(.38+.10*ribs,.22,.6)
        exposure=1.3;rounds=240;fraction=.48
    else:raise ValueError('Unknown terrain family')
    uplift[fixed]=0.
    # Channel power weakens smoothly into the receiving plain; no engraved
    # near-level trench is installed there to reach an isolated point root.
    mobility*=.12+.88*tectonic
    history=[];transport_delay=0.;initial=z.copy();grading_history=[]
    for step in range(rounds):
        z+=uplift
        z,grading=topology(z,roots)
        grading_history.append(grading)
        # Check the physical shape throughout growth, not only after export.
        rec,_=_d8_receivers(z,np.ones(z.shape,bool),50.)
        if np.any((rec<0)&~roots.ravel()):raise ValueError('Growth grade leaves an internal raw sink')
        candidate,area=incise(z[None],valid,fixed[None],nb,50.,np.array([50.]),mobility[None],
            exposure,threshold_cells=48.,outlets=roots[None])
        eroded,delay=erosion_step(z,candidate[0],fixed);transport_delay=max(transport_delay,delay)
        candidate=erode_curvature(eroded[None],valid,fixed[None],nb,50.,np.array([50.]),
            np.full(valid.shape,-np.inf),fraction=fraction,iterations=2)
        z,delay=erosion_step(eroded,candidate[0],fixed);transport_delay=max(transport_delay,delay)
        if step%20==0 or step==rounds-1:
            terminals=np.flatnonzero(_d8_receivers(z,np.ones(z.shape,bool),50.)[0]<0)
            if np.any(~roots.ravel()[terminals]):raise ValueError('Physical erosion creates an internal raw sink')
            history.append(dict(step=step+1,height_range_m=[float(z.min()),float(z.max())],
                uplift_grading=grading,internal_raw_sinks=0))
    before_material=z.copy()
    if family=='canyon_mesa':
        # One common rock sequence within this artificial example. Monotone
        # whole-surface transformation preserves existing valleys and divides.
        mapping=PchipInterpolator([0.,240.,340.,430.,500.,620.,700.,850.,980.,1200.,2000.],
            [0.,235.,340.,520.,550.,630.,820.,860.,905.,955.,1100.],extrapolate=True)
        z=mapping(z);fixed_height[fixed]=mapping(fixed_height[fixed])
    z3,passes=relax_banks(z[None],valid,fixed[None],nb,50.,np.array([50.]),critical[None],passes=64,directions=32)
    z,_=erosion_step(z,z3[0],fixed)
    z,final_grade=topology(z,roots)
    np.testing.assert_array_equal(z[fixed],fixed_height[fixed])
    unchanged,final_mfd=incise(z[None],valid,fixed[None],nb,50.,np.array([50.]),np.ones(valid.shape),
        0.,threshold_cells=48.,outlets=roots[None])
    np.testing.assert_array_equal(z,unchanged[0])
    raw_rec,_=_d8_receivers(z,np.ones(z.shape,bool),50.)
    rec=raw_rec.copy();rec[roots.ravel()]=-1
    order=np.argsort(-z.ravel(),kind='stable');area=np.full(z.size,2500.)
    # Root contact is an external receiving interface. Stop runoff on first
    # reaching it even if its ground continues downslope along that interface.
    receipt=np.zeros(z.size)
    for p in order:
        if roots.ravel()[p]:receipt[p]+=area[p]
        elif rec[p]>=0:area[rec[p]]+=area[p]
        else:raise ValueError('Final internal raw terminal')
    np.testing.assert_allclose(receipt.sum(),z.size*2500.,rtol=1e-12,atol=1e-5)
    return dict(height_m=z,initial_m=raw,pre_material_m=before_material,pre_erosion_m=initial,
        area_m2=area.reshape(z.shape),mfd_area_m2=final_mfd[0],receiver=rec.reshape(z.shape),
        raw_receiver=raw_rec.reshape(z.shape),axis_m=axis,
        roots=roots,fixed=fixed,fixed_height_m=fixed_height,critical_slope=critical,mobility=mobility,
        receiver_receipt_m2=receipt.reshape(z.shape),uplift_increment_m=uplift,
        core_half_m=core_half,physical_half_m=physical_half,family=family,stages=history,
        initial_grading=start_grade,final_grading=final_grade,bank_passes=passes,
        maximum_erosion_step_delay_m=transport_delay,native_spacing_m=50.,
        all_uplift_grading=grading_history,
        physical_contact='Artificial low-gradient eastern receiving interface, not LP geography or production chart edges',
        output_role='Actual constructed elevation, raw receivers and runoff area',morphology_state='development',
        no_world_cells=True,source_heights_used=False)
