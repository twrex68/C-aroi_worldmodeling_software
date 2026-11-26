"""Trace the opened mouth to the nearest reachable archived shelf center on native ocean."""
import heapq
import numpy as np
from mouth import D,RF,checked,geom,metric,output,read,save,sources


def run(out,folder=None):
    src=sources()
    with np.load(src['partition']) as pack:
        cls=pack['cls']
    frame=geom.sheet_geom('lp',*cls.shape)
    if folder is None:
        folder=D/'build_r1/out'
    info=read(folder/'GRADE.json')
    with np.load(folder/'mouth_96_on.npz') as pack:
        coords=np.column_stack(np.where(pack['new_channel']))+pack['origin_yx']
    ocean_start=np.array(info['crossing']['ocean_cell'])
    # Select a face shared by new channel and the receiving ocean.
    faces=[]
    for p in coords:
        for d in ((0,-1),(0,1),(1,0),(-1,0)):
            q=p+d
            if cls[tuple(q)]==0:
                distance=metric.gc_km(*frame.latlon(*ocean_start),*frame.latlon(*q))
                faces.append((float(distance),tuple(q),tuple(p)))
    _,start,mouth=min(faces)
    midpoint=(np.array(start)+mouth)*.5
    # Register every v7 center in a bounded 150 km neighborhood against native
    # water. Distances and the eventual walk use Cëaroi's physical metric.
    arch=checked(RF/'bathymetry_20260922_v7/bathymetry_v7.npz',
        '1bd47102a29cfd85fbf81b8d345bcf9120c09a3f26012fcde51047d7f4b9386c')
    with np.load(arch) as z:
        bed,land=z['z_bed'],z['land']
    lat,lon=metric.world_latlon(land.shape)
    slat,slon=frame.latlon(*midpoint)
    dist=metric.gc_km(slat,slon,lat[:,None],lon[None,:])
    rr,cc=np.where((dist<=150)&~land&np.isfinite(bed)&(bed<0))
    yy,xx=frame.inverse(lat[rr],lon[cc])
    candidates={}
    for r,c,y,x in zip(rr,cc,yy,xx):
        q=tuple(np.floor([y+.5,x+.5]).astype(int))
        if 0<=q[0]<cls.shape[0] and 0<=q[1]<cls.shape[1] and cls[q]==0:
            candidates[q]=(int(r),int(c),float(y),float(x))
    assert candidates
    # Obtain the wet-route distance, including the fractional last link.
    margin=np.array([2,2])
    pts=np.array([start,*candidates])
    low=np.maximum(0,pts.min(axis=0)-margin-48)
    high=np.minimum(cls.shape,pts.max(axis=0)+margin+49)
    wy,wx=np.mgrid[low[0]:high[0],low[1]:high[1]]
    la,lo=frame.latlon(wy,wx)
    ew=metric.gc_km(la[:,1:],lo[:,1:],la[:,:-1],lo[:,:-1])
    ns=metric.gc_km(la[1:],lo[1:],la[:-1],lo[:-1])
    best={start:0.}
    prev={}
    heap=[(0.,start)]
    endpoint=None
    limit=np.inf
    while heap:
        distance,p=heapq.heappop(heap)
        if distance>limit:
            break
        if distance!=best[p]:
            continue
        y,x=p
        i,j=p-low
        if p in candidates:
            r,c,_,_=candidates[p]
            true_distance=distance+float(metric.gc_km(la[i,j],lo[i,j],lat[r],lon[c]))
            if true_distance<limit:
                limit,endpoint=true_distance,p
        for dy,dx in ((0,-1),(0,1),(-1,0),(1,0)):
            q=(y+dy,x+dx)
            if np.any(q<low) or np.any(q>=high) or cls[q]!=0:
                continue
            step=ew[i,min(j,j+dx)] if dx else ns[min(i,i+dy),j]
            alt=distance+step
            if alt<best.get(q,np.inf):
                best[q]=alt
                prev[q]=p
                heapq.heappush(heap,(alt,q))
    assert endpoint is not None
    path=[endpoint]
    while path[-1]!=start:
        path.append(prev[path[-1]])
    r,c,y,x=candidates[endpoint]
    vertices=np.array([midpoint,*path[::-1],[y,x]])
    la,lo=frame.latlon(*vertices.T)
    s=np.r_[0.,np.cumsum(1000*metric.gc_km(la[:-1],lo[:-1],la[1:],lo[1:]))]
    assert np.all(np.diff(s)>0)
    # Sampled V7 cells are context. Only an actual offshore cell center is the
    # receiving control. Estimate the free bed between the two fixed endpoints.
    rows=np.argmin(abs(lat[:,None]-la),axis=0)
    cols=np.argmin(abs(metric.wrap_dlon(lon[:,None]-lo)),axis=0)
    results={}
    for pitch in (50,250):
        stations=np.r_[np.arange(0,s[-1],pitch),s[-1]]
        t=stations/s[-1]
        profile=info['sill_m']+(float(bed[r,c])-info['sill_m'])*t*t*(3-2*t)
        profile[[0,-1]]=[info['sill_m'],bed[r,c]]
        fixed=np.zeros(len(t),bool)
        fixed[[0,-1]]=True
        np.savez_compressed(out/f'profile_{pitch}.npz',distance_m=stations,bed_m=profile,
            fixed_control=fixed,control_only_bed_m=np.where(fixed,profile,np.nan))
        results[pitch]=len(t)
    save(out/'SHELF.json',dict(start_yx=list(map(int,start)),mouth_yx=list(map(int,mouth)),face_yx=midpoint.tolist(),
        endpoint_native_yx=[y,x],endpoint_latlon=[float(lat[r]),float(lon[c])],endpoint_world_rc=[r,c],
        shelf_m=float(bed[r,c]),sill_m=info['sill_m'],world_shape=list(bed.shape),
        archive_cell_km_yx=[float(metric.gc_km(lat[r],lon[c],lat[r+1],lon[c])),float(metric.gc_km(lat[r],lon[c],lat[r],lon[c+1]))],
        candidate_centers=len(candidates),route_yx=vertices.tolist(),distance_m=s.tolist(),
        archive_cells_at_vertices=[[int(a),int(b),None if land[a,b] else float(bed[a,b])] for a,b in zip(rows,cols)],
        profile_sizes=results,terrain_accepted=False))


if __name__=='__main__':
    run(output())
