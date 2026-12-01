"""Actual native terrain construction for the three-family comparison.

Whole dissected terrain, not objectives for a later height fit. F3's coherent
rock fields and multiple-receiver incision are reused. No reference DEM,
rejected terrain, final additive noise or individual swept-wall envelope enters.
All construction coefficients are provisional, not inferred geological rates.
"""
import heapq
import numpy as np
from numba import njit
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import maximum_filter,gaussian_filter
from world_model.evidence.fv31.form import noise,fabric,ease
from world_model.landscape_incision import incise,breach_forest,erode_curvature,relax_banks

PITCH=50.


def geology(x,y):
    belt,ribs,slabs,edges=fabric(x,y)
    warp_x=x+1350.*belt+430.*ribs
    warp_y=y+1020.*noise(x/6100.,y/5200.,81)+290.*slabs
    u=.82*warp_x+.57*warp_y;v=-.57*warp_x+.82*warp_y
    broad=noise(u/4200.,v/3600.,104)
    middle=noise((u+410.*ribs)/1600.,(v-260.*slabs)/1350.,38)
    small=noise((.45*u+.89*v)/570.,(-.89*u+.45*v)/460.,71)
    fine=noise((u+170.*slabs)/230.,(v+110.*ribs)/195.,62)
    # Fractured ridgelines exist in the initial mountain body. They are not
    # independent crest envelopes reinserted after valleys are carved.
    ridge=1.-np.abs(broad);minor=1.-np.abs(middle)
    return belt,ribs,slabs,edges,ridge,minor,small,fine


def initial(family,x,y,half):
    belt,ribs,slabs,edges,ridge,minor,small,fine=geology(x,y)
    front=1800.+1050.*noise(y/5800.,np.full_like(y,.3),42)+370.*ribs
    inland=np.maximum(front-x,0.)
    # Three synthetic through-valley zones cross a whole mountain body.
    # These broad structural weaknesses steer early drainage; no prescribed
    # local floor heights or independently swept side walls are installed.
    distances=[]
    for i,centre in enumerate((-5700.,650.,6900.)):
        axis=centre+650.*noise(x/6100.,np.full_like(x,i+.4),59)
        axis+=230.*noise(x/2100.,np.full_like(x,i+.9),32)
        distances.append(np.abs(y-axis))
    distance=np.minimum.reduce(distances)
    ground=130.+.005*(half-x)+2.e-7*distance**2
    resistance=np.clip(1.05+.50*belt+.35*ribs+.12*slabs,.22,2.)
    if family=='sharp_alpine':
        rise=1.-np.exp(-inland/2050.)
        body=rise*(550.+1700.*ridge+710.*minor+185.*small+53.*fine)
        width=420.+140.*(1.+ribs)+70.*slabs
        valley=1.-.94*np.exp(-.5*(distance/width)**2)
        z=ground+body*valley
        critical=np.clip(1.65+.6*ribs+.25*slabs,1.1,2.6)
        strength=.14;rounds=16
    elif family=='canyon_mesa':
        rise=1.-np.exp(-inland/2600.)
        body=rise*(710.+310.*ridge+210.*minor+62.*small+15.*fine)
        width=370.+130.*(1.+ribs)+65.*slabs
        valley=1.-.95*np.exp(-.5*(distance/width)**2)
        z=ground+body*valley
        critical=np.clip(1.35+.45*slabs+.22*ribs,.8,2.)
        strength=.18;rounds=18
    elif family=='hill_plain':
        rise=1.-np.exp(-inland/3400.)
        body=rise*(44.+138.*ridge+69.*minor+16.*small+3.5*fine)
        width=420.+120.*(1.+ribs)
        valley=1.-.87*np.exp(-.5*(distance/width)**2)
        z=ground+body*valley
        critical=np.clip(.48+.10*belt+.10*ribs,.28,.72)
        strength=.09;rounds=12
    else:raise ValueError('Unknown terrain family')
    return z,resistance,critical,strength,rounds,distance


@njit
def forest(z,roots):
    """Priority-flood topology from declared physical receiver points only.

    Flood levels are temporary ordering coordinates and are never terrain.
    New order is built from this terrain, not inherited from any LP chart.
    """
    ny,nx=z.shape;n=z.size;level=z.ravel().copy();seen=np.zeros(n,np.uint8)
    parent=np.full(n,-1,np.int64);order=np.empty(n,np.int64)
    heap=[(0.,np.int64(0))];heap.pop()
    for p in np.flatnonzero(roots.ravel()):
        seen[p]=1;heapq.heappush(heap,(float(level[p]),np.int64(p)))
    k=0
    while heap:
        value,p=heapq.heappop(heap);order[k]=p;k+=1;y,x=p//nx,p%nx
        for dy in range(-1,2):
            for dx in range(-1,2):
                yy,xx=y+dy,x+dx
                if not(dy or dx) or yy<0 or xx<0 or yy>=ny or xx>=nx:continue
                q=yy*nx+xx
                if seen[q]:continue
                seen[q]=1;parent[q]=p
                level[q]=max(level[q],np.nextafter(value,np.inf))
                heapq.heappush(heap,(float(level[q]),np.int64(q)))
    if k!=n:raise ValueError('Physical receiver forest did not cover native terrain')
    return parent,order


def drain(z,roots):
    parent,order=forest(z,roots)
    out,_=breach_forest(z,np.ones(z.shape,bool),roots,parent,np.full(z.size,.002),order)
    delta=out-z
    return out,dict(raised_cells=int(np.count_nonzero(delta>1e-8)),
        lowered_cells=int(np.count_nonzero(delta<-1e-8)),max_raise_m=float(max(0.,delta.max())),
        max_cut_m=float(max(0.,-delta.min())),post_export_conditioning=False)


def build(family,core_half=12800.):
    physical_half=core_half+3200.
    axis=np.arange(-physical_half,physical_half+1.,PITCH);x,y=np.meshgrid(axis,axis)
    raw,mobility,critical,strength,rounds,distance=initial(family,x,y,physical_half)
    roots=np.zeros(raw.shape,bool)
    # Receiver points are part of the manufactured hydrological example.
    # They are not LP places or numerical crop-edge exits in production.
    for centre in (-5700.,650.,6900.):
        if abs(centre)<physical_half-1000.:
            r=int(np.argmin(np.abs(axis-centre)));roots[r,-1]=True
    raw[roots]=110.+np.arange(roots.sum())*3.
    z,initial_grading=drain(raw,roots)
    shape=(1,)+z.shape;valid=np.ones(shape,bool);fixed=roots[None].copy()
    nb=np.full((1,3,3),-1,np.int64);nb[0,1,1]=0
    # Preserve a few true summits and their shared neighborhoods, rather than
    # freezing long invented ridge strips or every plateau cell.
    maxima=(z==maximum_filter(z,size=31,mode='nearest'))&(x<0)&(z>np.percentile(z,85))
    points=np.argwhere(maxima)
    points=points[np.argsort(-z[maxima])][:5]
    for r,c in points:fixed[0,r,c]=True
    summits=fixed[0]&~roots
    original=z.copy();states=[]
    for step in range(rounds):
        z3,area=incise(z[None],valid,fixed,nb,50.,np.array([50.]),mobility[None],strength,
            threshold_cells=32.,outlets=roots[None])
        z3=erode_curvature(z3,valid,fixed,nb,50.,np.array([50.]),np.full(shape,-np.inf),
            fraction=.32 if family!='hill_plain' else .44,iterations=2)
        z=z3[0]
        if step in (0,rounds-1):states.append(dict(step=step+1,range_m=[float(z.min()),float(z.max())]))
    process=z.copy()
    if family=='canyon_mesa':
        # Shared horizontal rock packages change the whole dissected body.
        # A monotone mapping retains valley/ridge connectivity and raw falls.
        potential=[0.,160.,240.,330.,385.,475.,540.,650.,730.,850.,1000.,1600.]
        strata=[0.,150.,240.,475.,500.,540.,785.,825.,860.,900.,930.,1000.]
        mapping=PchipInterpolator(potential,strata,extrapolate=True)
        z=mapping(z)
    fixed_height=z[fixed[0]].copy()
    z3,bank_passes=relax_banks(z[None],valid,fixed,nb,50.,np.array([50.]),critical[None],passes=64,directions=32)
    z3=erode_curvature(z3,valid,fixed,nb,50.,np.array([50.]),np.full(shape,-np.inf),
        fraction=.22 if family!='hill_plain' else .45,iterations=4 if family!='hill_plain' else 12)
    z=z3[0]
    np.testing.assert_array_equal(z[fixed[0]],fixed_height)
    z,final_grading=drain(z,roots)
    if np.max(np.abs(z[fixed[0]]-fixed_height))>1e-8:
        raise ValueError('Final drainage conflicts with a saved physical height control')
    from world_model.district_descriptors import _d8_receivers
    rec,_=_d8_receivers(z,np.ones(z.shape,bool),50.)
    terminals=np.flatnonzero(rec<0);declared=np.flatnonzero(roots)
    if not set(terminals).issubset(set(declared)):raise ValueError('Unsanctioned raw terrain terminal')
    return dict(height_m=z,initial_m=raw,pre_material_m=process,pre_erosion_m=original,
        area_m2=area[0],receiver=rec.reshape(z.shape),axis_m=axis,roots=roots,summits=summits,
        fixed=fixed[0],fixed_height_m=np.where(fixed[0],z,np.nan),critical_slope=critical,
        mobility=mobility,core_half_m=core_half,physical_half_m=physical_half,family=family,
        stages=states,initial_grading=initial_grading,final_grading=final_grading,bank_passes=bank_passes,
        native_spacing_m=50.,output_role='Actual constructed elevation and drainage, not a detail target',
        morphology_state='development',no_world_cells=True,source_heights_used=False)
