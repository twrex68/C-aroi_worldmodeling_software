"""Build gently draining alluvial relief against the measured regional plain and the receiving face."""
import hashlib
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

import cearoi_metric_v1 as planet
import l3_plains_stage_v153 as plains
from world_model.district_carver import LEVEL_PLAIN_FORM
from world_model.evidence.cj30.drain import repair
from world_model.lp_plain_catchment import raw_receivers, OFFSETS
from world_model.evidence.dl29.terrain import measured, profile


def regional_base(edge, pitch, sub, distances):
    """Interpolate the spherical marine distances and blend the existing low-coast grade into R20."""
    h = edge.size
    sy,sx = sub
    w = (distances.shape[1]-2)*sx
    yy,xx=np.mgrid[:h,:w+1]
    # Support starts at (owner top-1, owner left-1). Column zero is inherited.
    yn=.5+(yy+.5)/sy
    xn=.5+(xx-.5)/sx
    coast_km=map_coordinates(distances,[yn,xn],order=1,mode='nearest',prefilter=False)
    travel=xx*pitch[:,None]*.001
    local=edge[:,None]+.060*travel
    regional=planet.plains_height_m(coast_km)*np.minimum(coast_km/90.,1.)
    regional=np.maximum(regional,local)
    # An inherited low coastal plain is progressively freed from its surveyed contact.
    # The 100 km scale puts the short transition inside the regional lowland province.
    mix=-np.expm1(-(travel/100.)**2)
    return np.asarray(local+mix*(regional-local),dtype=np.float32)


def connect_fixed_depressions(terrain,regional,fixed,receive,dy,dx):
    """Cut the least relief on a westward path from a stranded immutable anchor to raw drained ground."""
    h,w=terrain.shape
    rec=raw_receivers(terrain,~receive,dy,dx)
    end=np.where(rec>=0,rec,np.arange(rec.size).reshape(h,w)).ravel()
    for _ in range(rec.size.bit_length()):
        end=end[end]
    good=receive.ravel()[end].reshape(h,w).copy()
    stranded=np.argwhere(fixed & ~good)
    record=dict(stranded_anchors=len(stranded),anchors_without_lower_neighbour=int((fixed & ~receive & (rec<0)).sum()),
                cut_cells=0,maximum_cut_m=0.,longest_route_cells=0)
    if not len(stranded):
        return terrain,record
    z=terrain.copy()
    for sy,sx in stranded:
        y,x=int(sy),int(sx)
        path=[]
        while not good[y,x]:
            if any(0<=y+j<h and 0<=x+i<w and good[y+j,x+i] and z[y+j,x+i]<z[y,x]
                   for j,i in OFFSETS):
                good[y,x]=True
                break
            options=[]
            for ny in range(max(0,y-1),min(h,y+2)):
                nx=x-1
                if nx<0 or regional[ny,nx]>=z[y,x]-1.e-6:
                    continue
                allowed=max(float(regional[ny,nx]),float(z[y,x])-1.e-5)
                cut=max(0.,float(z[ny,nx])-allowed)
                if fixed[ny,nx] and cut:
                    continue
                options.append((cut,z[ny,nx],abs(ny-y),ny,nx))
            if not options:
                raise ShapeLimit(f'Fixed drainage anchor at {(sy,sx)} has no descending admissible path')
            cut,_,_,ny,nx=min(options)
            path.append((y,x))
            if cut:
                # Lowering an already drained pixel can put its former next step uphill.
                # Continue until its new level has a physically downhill route.
                good[ny,nx]=False
                z[ny,nx]-=cut
                record['cut_cells']+=1
                record['maximum_cut_m']=max(record['maximum_cut_m'],cut)
            assert z[ny,nx]<z[y,x]
            y,x=ny,nx
        for pos in path:
            good[pos]=True
        record['longest_route_cells']=max(record['longest_route_cells'],len(path))
    assert np.array_equal(z[fixed],terrain[fixed]) and np.all(z>=regional-1.e-6)
    return z,record


class ShapeLimit(Exception):
    pass


def fit_raw_paths(z,base,fixed,receive,dy,dx,token):
    z,details=connect_fixed_depressions(z,base,fixed,receive,dy,dx)
    try:
        fitted,rep=repair(z,fixed,receive,dy,dx)
    except (AssertionError,ValueError) as exc:
        # Retain a physically unresolved panel separately. Only fully routed panels can be exported.
        raise ShapeLimit(str(dict(panel=token,reason='Raw connectivity at a fixed margin failed',
                             fixed_paths=details,error=str(exc)))) from exc
    assert np.array_equal(fitted[fixed],base[fixed])
    return fitted,dict(fixed_paths=details,priority_grade=rep)


def carve_panel(base, frame, token, dy, dx):
    h,w=base.shape
    fixed=np.zeros((h,w),dtype=bool)
    fixed[[0,-1]]=True
    fixed[:,[0,1,-2,-1]]=True
    receive=np.zeros_like(fixed)
    receive[:,0]=True
    prof=profile()
    typical=prof['typical_values']
    ranges=prof['referee_ranges']
    seed=int.from_bytes(hashlib.sha256(token.encode('utf-8')).digest()[:4],'little') % 2147483647
    # The drainage-first district constructor makes relief above the prescribed regional surface.
    def construct(surface):
        return plains.carve_reference_district_network_first_form(
            surface,np.zeros_like(fixed),fixed,receive,typical,metric_frame=frame,spacing_m=50.,seed=seed,
            taper_m=1000.,enabled=True,construction=dict(form=LEVEL_PLAIN_FORM,raise_relief_factor=2.,
                max_lower_m=1.55*typical['relief_1km_mw_m']))
    mode='regional grade'
    try:
        terrain,_,r=construct(base)
    except ValueError as exc:
        if str(exc)!='Registered limits leave no descending route to a fixed cell':
            raise
        # An intrinsic lowland chart supplies only the local relief when the regional
        # grade causes a closed ramp/tributary loop. Restore the true grades everywhere.
        shape_base=np.broadcast_to(1.+np.arange(w)[None,:]*.00006*dx[:,None],base.shape).astype(np.float32)
        try:
            local,_,r=construct(shape_base)
        except ValueError as retry:
            if str(retry)==str(exc):
                raise ShapeLimit(str(dict(panel=token,reason=str(retry)))) from retry
            raise
        terrain=base.astype(float)+(local.astype(float)-shape_base)
        mode='graded local relief on regional datum'
    assert np.array_equal(terrain[fixed],base[fixed])
    original_drainage=bool(r['component_drainage_pass'])
    # Network-first records drainage before its float32 handoff. Grade any stranded
    # float32 cells using their original fixed perimeter, then check the final native grid.
    terrain,initial_repair=fit_raw_paths(terrain.astype(np.float64),base,fixed,receive,dy,dx,token)
    if np.max(terrain-base)>2*typical['relief_1km_mw_m']+1e-5:
        raise ShapeLimit(str(dict(reason='a drainage repair exceeded the regional rise limit',repair=initial_repair)))
    metrics={}
    for scale in (1.,.90,.80,.70,1.08,.60):
        candidate=base+(terrain.astype(np.float64)-base)*scale
        if candidate.size and np.max(candidate-base)>2*typical['relief_1km_mw_m']+1e-5:
            continue
        # Keep the native coastal outlets while fitting the low alluvial relief on its grade.
        candidate,repair_report=fit_raw_paths(candidate,base,fixed,receive,dy,dx,token)
        metrics,bad=measured(candidate,np.zeros_like(fixed),frame,ranges)
        if not bad:
            return candidate, dict(scale=scale,seed=seed,measures=metrics,repair=repair_report,
                                   relief_construction=mode,original_constructor_drainage=original_drainage,initial_repair=initial_repair)
    raise ShapeLimit(str(metrics))


def build_surface(site, edge, latitude, source_frame):
    sy,sx=site['sub']
    a,b,c,d=site['owner']
    h=(c-a)*sy
    w=(d-b)*sx
    assert len(edge)==h
    f=source_frame
    dy=f['dlat_deg']*planet.KM_PER_DEG*1000
    dx=f['dlon_deg']*planet.KM_PER_DEG*1000*np.cos(np.radians(latitude))
    assert 0<min(dy,dx.min()) and max(dy,dx.max())<=50.000001
    regional=regional_base(edge,dx,site['sub'],np.asarray(site['coast_km'],float))
    assert regional.shape==(h,w+1) and np.array_equal(regional[:,0],edge)
    assert np.all(np.diff(regional,axis=1)>0),'Regional land slopes away from the nominated receiving coast'
    # Retain long complete hillsides where the constructor's native-cell budget permits.
    max_width=min(510,245000//h-1)
    groups=max(1,int(np.ceil(w/max_width)))
    cuts=np.rint(np.linspace(0,w,groups+1)).astype(int)
    inside=np.empty(regional.shape,dtype=np.float64)
    panels=[]
    origin=f['lon_w']+f['W']*f['dlon_deg']
    for l,r in zip(cuts[:-1],cuts[1:]):
        l,r=int(l),int(r)
        fr=dict(f,W=r-l+1,lon_w=origin+(l-1)*f['dlon_deg'])
        z,p=carve_panel(regional[:,l:r+1].copy(),fr,f"{site['id']}/{b}/{l}",dy,dx)
        if l:
            assert np.array_equal(inside[:,l],z[:,0])
        inside[:,l:r+1]=z
        panels.append(dict(first=l,last=r,**p))
    assert np.array_equal(inside[:,0],edge)
    new=inside[:,1:]
    frame=dict(f,H=h,W=w,lon_w=origin)
    # The registered referee measures bounded windows. Long strips are also measured
    # across construction seams using overlapping windows of the original 50 m cells.
    span=245000//h
    rosters=[(0,w)] if w<=span else [(s,min(s+span,w)) for s in range(0,w-span+1,max(1,span//2))]
    if rosters[-1][1]<w:
        rosters.append((w-span,w))
    complete=[]
    for start,end in rosters:
        window=new[:,start:end]
        subframe=dict(frame,W=end-start,lon_w=frame['lon_w']+start*frame['dlon_deg'])
        m,bad=measured(window,np.zeros_like(window,bool),subframe,profile()['referee_ranges'])
        if bad:
            raise ShapeLimit(str(dict(columns=[start,end],metrics=m,failed=bad)))
        complete.append(dict(columns=[start,end],measures=m))
    return new,frame,panels,complete,dy,dx
