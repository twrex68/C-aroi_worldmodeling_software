"""Open each actual coastal face, grade the adjoining hills and retain all signed P9 donors."""
from pathlib import Path
import os,heapq
import numpy as np
from numba import njit
from scipy import ndimage
from cearoi_metric_v1 import RADIUS_KM
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from world_model.lp_plain_catchment import raw_receivers
from census import cli,HERE,EV,save
from outer_relief import boundary_floor
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('ud_outer_read',HERE/'outer_read.py')
reader=module_from_spec(spec);spec.loader.exec_module(reader)
MOVES=reader.MOVES

@njit(cache=False)
def protected_paths(code,starts):
    h,w=code.shape;marked=np.zeros((h,w),np.bool_)
    for y0 in range(h):
        for x0 in range(w):
            if not starts[y0,x0]:continue
            y,x=y0,x0
            while not marked[y,x]:
                marked[y,x]=True;k=code[y,x]
                if k==8:break
                assert k<8
                v,u=MOVES[k];y+=v;x+=u
    return marked

@njit(cache=False)
def coastal_grade(allowed,sea,floor,grade,dy,ew,gmax):
    h,w=allowed.shape
    level=np.full((h,w),np.inf)
    q=[(0.,-1)];heapq.heappop(q)
    for y in range(h):
        for x in range(w):
            if sea[y,x]:
                level[y,x]=0.;heapq.heappush(q,(0.,y*w+x))
    while q:
        z,j=heapq.heappop(q);r,c=j//w,j%w
        if z!=level[r,c]:continue
        for i in range(8):
            v,u=MOVES[i];y,x=r+v,c+u
            if y<0 or x<0 or y>=h or x>=w or not allowed[y,x]:continue
            ds=np.hypot(v*dy,u*(ew[y]+ew[r])*.5)
            cand=max(floor[y,x],z+.5*(grade[r,c]+grade[y,x])*ds)
            if cand<level[y,x] and cand<gmax:level[y,x]=cand;heapq.heappush(q,(cand,y*w+x))
    return level

@njit(cache=False)
def grade_to_receivers(target,allowed,seeds,ns,ew):
    """Retain the terrain where it descends; fit a continuous grade to actual fixed recipients."""
    h,w=allowed.shape
    result=np.full((h,w),np.inf)
    q=[(0.,-1)];heapq.heappop(q)
    for y in range(h):
        for x in range(w):
            if seeds[y,x]:
                result[y,x]=target[y,x];heapq.heappush(q,(target[y,x],y*w+x))
    while q:
        level,i=heapq.heappop(q);y,x=i//w,i%w
        if level!=result[y,x]:continue
        for j in range(8):
            vr,vc=MOVES[j];yy,xx=y+vr,x+vc
            if yy<0 or xx<0 or yy>=h or xx>=w or not allowed[yy,xx]:continue
            length=np.hypot(vr*ns,vc*(ew[y]+ew[yy])*.5)
            value=max(target[yy,xx],level+.0003*length)
            if value<result[yy,xx]:
                result[yy,xx]=value;heapq.heappush(q,(value,yy*w+xx))
    return result

def encode(rec,nonterminal,terminal):
    code=np.full(rec.shape,255,np.uint8)
    ids=np.flatnonzero(nonterminal);offset=rec.ravel()[ids]-ids
    for i,(v,u) in enumerate(MOVES[:-1]):
        sel=ids[offset==v*rec.shape[1]+u];code.ravel()[sel]=i
    code[terminal]=8
    assert (code[nonterminal]<8).all()
    return code

def revised(store,b,blob,source):
    field,new,old,wet,oldcode,lat,lon=reader.joined(store,b,blob)
    orig=old|new;dry=orig&~wet
    a,bx,c,d=b['native_bbox'];f=b['frame'];h,w=field.shape
    rr=np.arange(h)//f['sub_y'];cc=np.arange(w)//f['sub_x']
    with np.load(source) as z:
        actual=z['water'][np.ix_(rr,cc)];source_dry=z['source'][np.ix_(rr,cc)]&dry
        env=z['envelope_m'];local=z['valid']
    # Supply every marine receiver within one D8 step of the built coast, including
    # diagonal contacts, and retain the original dry/sea classification throughout.
    sea=ndimage.binary_dilation(orig,np.ones((3,3),bool))&actual
    extra=sea&~orig;sea|=oldcode==8
    assert extra.any() and not np.any(extra&dry)
    ns=RADIUS_KM*1000*np.radians(-np.diff(lat).mean());ew=RADIUS_KM*1000*np.cos(np.radians(lat))*np.radians(np.diff(lon).mean())
    # Give the source its signed inland course before allowing water to take
    # the nearer, distinct coastal receivers. Four fine cells leave a land divide.
    inset=ndimage.binary_dilation(extra,structure=np.ones((3,3),bool),iterations=4)
    safe=dry&(~inset|source_dry)
    safe_surface=grade_to_receivers(field,safe,wet,ns,ew)
    assert np.isfinite(safe_surface[source_dry]).all()
    safe_area=np.isfinite(safe_surface);selected=safe_area&(safe|wet)
    safe_surface[~selected]=np.nan
    marine_old=oldcode==8
    safe_rec=raw_receivers(safe_surface,selected&~marine_old,ns,ew)
    safe_code=encode(safe_rec,selected&~marine_old,marine_old)
    protected=protected_paths(safe_code,source_dry)|wet
    workarea=dry&~protected
    eligible_rim=(safe_code<8)&protected&ndimage.binary_dilation(workarea,np.ones((3,3),bool))
    lower=boundary_floor(safe_surface,safe_code,eligible_rim,workarea,ns,ew)
    nearest_water=ndimage.maximum_filter(np.where(wet,field,-np.inf),size=3,mode='constant',cval=-np.inf)
    lower=np.maximum(lower,nearest_water+.02)
    # Natural seaward slopes vary with registered local hill relief. Native sea
    # receives the nearest supporting inland slope, avoiding a flat-water dilution.
    coords=ndimage.distance_transform_edt(~local,return_indices=True,return_distances=False)
    native_grade=np.clip(.09+.12*env[tuple(coords)]/3600,.09,.22)
    grade=native_grade[np.ix_(rr,cc)]
    arrival=coastal_grade(workarea,sea,lower,grade,ns,ew,float(np.nanmax(field))+1.)
    updated=np.maximum(lower,np.minimum(field,arrival));updated[protected]=safe_surface[protected];updated[extra]=0.
    shore_fit=grade_to_receivers(updated,workarea,protected|sea,ns,ew)
    assert np.isfinite(shore_fit[workarea]).all()
    updated[workarea]=shore_fit[workarea]
    changed=dry&(updated!=field)
    active=orig|sea
    sea_old=oldcode==8;river=wet&~sea_old
    rec=raw_receivers(updated,active&~sea,ns,ew)
    assert np.all(rec[active&~sea]>=0)
    ids=np.flatnonzero(active&~sea)
    code=encode(rec,active&~sea,sea)
    assert (code[active]<=8).all()
    keep=protected&~sea;shift=keep&(code!=safe_code)
    recdiff=np.flatnonzero(shift);anchors=np.ravel_multi_index(np.where(np.isfinite(field)&(oldcode==8)),field.shape)
    # Multiple raster recipients at the same approved geographic mouth are equivalent.
    t=np.arange(field.size,dtype=np.int32)
    t[ids]=rec.ravel()[ids]
    for i in range(field.size.bit_length()): t=t[t]
    tr,tc=np.divmod(t,w);signed=np.array([6550,3453])
    mouth=(a+tr//f['sub_y']==signed[0])&(bx+tc//f['sub_x']==signed[1])
    assert sea.ravel()[t[np.flatnonzero(active)]].all()
    source_to_mouth=mouth[np.flatnonzero(source_dry)].sum();fresh_to_mouth=mouth[np.flatnonzero(river)].sum()
    old_mouth=oldcode==8
    assert not shift.any() or source_to_mouth==source_dry.sum()
    assert source_to_mouth==source_dry.sum() and fresh_to_mouth==river.sum(),(
        'Actual sources/trunk diverted',int(source_to_mouth),int(source_dry.sum()),int(fresh_to_mouth),int(river.sum()))
    delta=np.flatnonzero(changed);rd=np.flatnonzero(active&(code!=oldcode));extra_ids=np.flatnonzero(extra)
    native_sinks=np.stack((a+tr//f['sub_y'],bx+tc//f['sub_x']),axis=1)
    destinations,count=np.unique(native_sinks[np.flatnonzero(dry)],axis=0,return_counts=True)
    old_height=field.ravel()[delta];new_height=updated.ravel()[delta]
    coast_adj=ndimage.binary_dilation(sea,np.ones((3,3),bool))&dry
    return dict(changed_land_flat=delta.astype(np.int32),regraded_land_m=new_height,changed_receiver_flat=rd.astype(np.int32),
        changed_receiver_code=code.ravel()[rd],new_sea_flat=extra_ids.astype(np.int32),latitude=lat,longitude=lon),dict(
        shape=[h,w],changed_dry=int(len(delta)),changed_previous_lower_dry=int((changed&old).sum()),changed_upper_dry=int((changed&new).sum()),
        new_0m_marine_cells=int(len(extra_ids)),raw_receivers_updated=int(len(rd)),protected_paths=int(keep.sum()),
        passing_protected_donor_changes=int(len(recdiff)),unchanged_source_elevations=bool(np.array_equal(updated[source_dry],field[source_dry])),
        all_source_starts_reach_original_mouth=int(source_to_mouth),fine_source_cells=int(source_dry.sum()),freshwater_starts_to_original_mouth=int(fresh_to_mouth),
        additional_native_sea_destinations=len(destinations)-1,dry_at_signed_mouth=int(mouth[np.flatnonzero(dry)].sum()),dry_at_other_coast=int((~mouth[np.flatnonzero(dry)]).sum()),
        greatest_coastal_lowering_m=float((old_height-new_height).max()),median_coastward_lowering_m=float(np.median(old_height-new_height)),
        raised_land=int((new_height>old_height).sum()),greatest_raised_land_m=float((new_height-old_height).max()),
        inner_path_cells_raised=int(np.count_nonzero(protected&(safe_surface>field))),
        maximum_inner_path_raise_m=float(np.max((safe_surface-field)[protected])),
        coast_adjacent_before_min_max_m=[float(field[coast_adj].min()),float(field[coast_adj].max())],
        coast_adjacent_after_min_max_m=[float(updated[coast_adj].min()),float(updated[coast_adj].max())],
        native_receivers=[dict(yx=y.tolist(),dry_donors=int(n)) for y,n in zip(destinations,count,strict=True)])

def run(work,out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    outer=load_json(store/'restart/P9/upper-hills/build.json');geo=store/'restart/P9/upper-hills/native-inputs.npz'
    declared.require_inside('lp',outer['native_bbox'],root=data)
    delta,metrics=revised(store,outer,store/'restart/P9/upper-hills/hills.npz',geo)
    result=out/'SHORE.npz';np.savez_compressed(result,**delta)
    save(out/'SHORE.json',dict(status='BUILT',**metrics,overlay=file_identity(result),geography=file_identity(geo)))

if __name__=='__main__':cli(run)
