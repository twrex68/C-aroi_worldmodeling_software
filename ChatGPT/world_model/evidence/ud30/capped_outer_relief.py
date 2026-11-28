"""Grade previously uncovered P9 slopes to the actual faces of the complete lower valley."""
import heapq
import numpy as np
from numba import njit
from scipy import ndimage
from world_model.lp_plain_catchment import OFFSETS,raw_receivers
from world_model.lp_isthmus_valley import fin_rise

MOVES=np.array(OFFSETS,np.int32)
@njit(cache=False)
def propagate(potential,cap,new,old,old_height,floor,dy,ew):
    h,w=new.shape
    best=np.full(new.shape,np.inf)
    queue=[(0.,-1)];heapq.heappop(queue)
    # Only installed cells on the joining rim supply source heights.
    for y in range(h):
        for x in range(w):
            if old[y,x]:
                for i in range(8):
                    v,u=MOVES[i]
                    yy,xx=y+v,x+u
                    if 0<=yy<h and 0<=xx<w and new[yy,xx]:
                        best[y,x]=old_height[y,x]
                        heapq.heappush(queue,(old_height[y,x],y*w+x))
                        break
    while queue:
        level,j=heapq.heappop(queue)
        y,x=j//w,j%w
        if level!=best[y,x]:continue
        for i in range(8):
            v,u=MOVES[i];yy,xx=y+v,x+u
            if yy<0 or xx<0 or yy>=h or xx>=w or not new[yy,xx]:continue
            length=np.hypot(v*dy,u*(ew[y]+ew[yy])*.5)
            # Dissect a high fin on its approach. Positive increments summed
            # over a series of fins would stack one crest atop the previous one.
            approach=-np.expm1(-length/1350.)
            ascent=max(.001*length,(potential[yy,xx]-level)*approach)
            candidate=max(level+ascent,floor[yy,xx])
            if candidate<=cap[yy,xx] and candidate<best[yy,xx]:
                best[yy,xx]=candidate
                heapq.heappush(queue,(candidate,yy*w+xx))
    return best

def boundary_floor(oldfield,orig_code,edge,new,ns,ew):
    """Minimum new height needed for each existing donor to keep its steepest receiver."""
    lower=np.full(new.shape,-np.inf)
    r,c=np.where(edge);k=orig_code[r,c];assert (k<8).all()
    dy,dx=MOVES[k].T
    slope=(oldfield[r,c]-oldfield[r+dy,c+dx])/np.hypot(dy*ns,dx*ew[r])
    assert (slope>0).all()
    h,w=new.shape
    for v,u in MOVES:
        yy=r+v;xx=c+u;ok=(yy>=0)&(yy<h)&(xx>=0)&(xx<w)
        i=np.flatnonzero(ok);i=i[new[yy[i],xx[i]]]
        floor=oldfield[r[i],c[i]]-slope[i]*np.hypot(v*ns,u*ew[r[i]])+.0003
        np.maximum.at(lower,(yy[i],xx[i]),floor)
    return lower

def fit(potential,cap,new,oldfield,code,ns,ew):
    old=np.isfinite(oldfield)
    edge=ndimage.binary_dilation(new,np.ones((3,3),bool))&old
    assert edge.any()
    floor=boundary_floor(oldfield,code,edge,new,ns,ew)
    terrain=propagate(potential,cap,new,edge,oldfield,floor,ns,ew)
    assert np.isfinite(terrain[new]).all(),'An eligible hill is detached from the signed valley'
    terrain[old]=oldfield[old];terrain[~(new|old)]=np.nan
    rec=raw_receivers(terrain,new|edge,ns,ew);r,c=np.where(edge)
    dr,dc=MOVES[code[r,c]].T
    assert np.array_equal(rec[r,c],(r+dr)*new.shape[1]+c+dc),'A fixed lower valley donor changed'
    assert (rec[new]>=0).all()
    return terrain,rec,edge

def fixtures():
    result=[]
    for n in (95,165):
        y,x=np.indices((n,n));ns=49.;ew=np.full(n,48.)
        old=x<15;new=~old
        base=112.+x*.08+.03*y
        wave=base+12*np.sin(x/20)+3*np.cos(y/17+x/13)
        lower=np.where(old,base,np.nan)
        rec=raw_receivers(lower,old,ns,ew)
        code=np.full(old.shape,8,np.uint8)
        for i,(v,u) in enumerate(MOVES):
            ix=np.flatnonzero(old)
            good=rec.ravel()[ix]-ix==v*n+u
            code.ravel()[ix[good]]=i
        surface,_,edge=fit(wave,np.full(wave.shape,250.),new,lower,code,ns,ew)
        assert np.array_equal(surface[old],base[old])
        result.append(dict(geometry=[n,n],new_samples=int(new.sum()),unchanged_rim=int(edge.sum())))
    return result

def extend(inp,source,tr,inner,b0):
    a,b,c,d=source['native_bbox'];ia,ib,ic,id_=b0['inputs']['native_bbox']
    f=b0['frame'];sy,sx=f['sub_y'],f['sub_x']
    h,w=(c-a)*sy,(d-b)*sx
    rr=a-.5+(np.arange(h)+.5)/sy;cc=b-.5+(np.arange(w)+.5)/sx
    lat=np.asarray(tr.latlon(rr,b)[0]);lon=np.asarray(tr.latlon(a,cc)[1])
    ns=float(tr.step_km(lat.mean())[0])*1000/sy;ew=np.asarray(tr.step_km(lat)[1])*1000/sx
    assert max(ew.max(),ns)<=50.
    oldfield=np.full((h,w),np.nan);oldcode=np.full((h,w),255,np.uint8)
    # Intersect rectangular storage frames. Every finite inner cell must fit.
    au,bu=max(a,ia),max(b,ib);cu,du=min(c,ic),min(d,id_)
    target=np.s_[(au-a)*sy:(cu-a)*sy,(bu-b)*sx:(du-b)*sx]
    take=np.s_[(au-ia)*sy:(cu-ia)*sy,(bu-ib)*sx:(du-ib)*sx]
    inner_stage=inner['water_surface_m'];inner_height=inner['terrain_m']
    oldfield[target]=np.where(np.isfinite(inner_stage[take]),inner_stage[take],inner_height[take])
    oldcode[target]=inner['receiver_code'][take]
    old=np.isfinite(oldfield);assert old.sum()==b0['dry_cells']+b0['wet_cells']
    ny=np.floor(rr+.5).astype(int)-a;nx=np.floor(cc+.5).astype(int)-b
    eligible=inp['valid'][np.ix_(ny,nx)];new=eligible&~old
    # Rim constraints apply at every point. Native target relief is independent
    # of the grade solution and carries the 60 km R102 summit envelope.
    pot=np.zeros((h,w));cap=np.zeros((h,w));axis=np.asarray(source['axis']);step=np.array(source['spacing_km'])
    bg=inp['expected_plain_m'];env=inp['envelope_m']
    for top in range(0,h,64):
        stop=min(top+64,h)
        yr,xr=np.where((new|old)[top:stop]);r=rr[yr+top];s=cc[xr]
        points=np.stack((r-a,s-b))
        base=ndimage.map_coordinates(bg,points,order=1,mode='nearest')
        local=ndimage.map_coordinates(env,points,order=1,mode='nearest')
        north,east=r*step[0],s*step[1]
        along=north*axis[0]+east*axis[1];across=-north*axis[1]+east*axis[0]
        phase=2*np.pi*(across/45.+.26*np.sin(along/42.))
        rise=fin_rise(phase,.18*local,.35*local)
        # Smaller undulations split the flanks into ridges and tributary hollows.
        texture=(.042*np.sin(along*.85+.55*np.sin(1.43*across))+
                 .012*np.cos(2.8*across+.9*np.sin(along*3.8))+
                 .002*np.sin(along*21.5+across*12.6))
        cap[yr+top,xr]=base+.35*local
        pot[yr+top,xr]=np.minimum(base+rise*(1.+texture),cap[yr+top,xr])
    field,rec,edge=fit(pot,cap,new,oldfield,oldcode,ns,ew)
    assert np.all(field[new]<=cap[new])
    idx=np.flatnonzero(new);offset=rec.ravel()[idx]-idx;route=np.full((h,w),255,np.uint8)
    for i,(v,u) in enumerate(MOVES):route.ravel()[idx[offset==v*w+u]]=i
    assert (route[new]<8).all()
    field[~new]=np.nan
    lat_n,lon_w=tr.latlon(a-.5,b-.5)
    frame=dict(H=int(h),W=int(w),lat_n=float(lat_n),lon_w=float(lon_w),dlat_deg=f['dlat_deg'],dlon_deg=f['dlon_deg'],
        sub_y=sy,sub_x=sx,south_pitch_m=ns,min_east_pitch_m=float(ew.min()),max_east_pitch_m=float(ew.max()))
    meta=dict(frame=frame,eligible_cells=int(eligible.sum()),original_source=(int(inp['source'][inp['valid']].sum())),
        added_dry=int(new.sum()),old_samples=int(old.sum()),shared_rim=int(edge.sum()),new_min_max_m=[float(field[new].min()),float(field[new].max())],
        envelope_m=[float(env[inp['valid']].min()),float(env[inp['valid']].max())],
        max_above_local_R102_peak_m=float(np.max(field[new]-cap[new])),
        raw_target_minus_built_percentiles_m=np.percentile(pot[new]-field[new],[0,10,50,90,100]).tolist(),
        half_width_km=12.,native_bbox=source['native_bbox'])
    return dict(land_height_m=field,receiver_code=route,latitude=lat,longitude=lon),meta
