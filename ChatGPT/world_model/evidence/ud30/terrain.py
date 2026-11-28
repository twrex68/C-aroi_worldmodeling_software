"""Build a fine P9 river and hill-valley on the registered native chart."""
import numpy as np
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from world_model.lp_isthmus_valley import fin_rise
from world_model.lp_plain_catchment import raw_receivers,OFFSETS

def curve(route,step):
    """Continuous line with signed terminals, rounded bends and smaller sinuous reaches."""
    guide=route.astype(float).copy()
    # End just inside the first marine face, leaving the native east coast in place.
    guide[-1]=guide[-2]+.52*(guide[-1]-guide[-2])
    metric=guide*step
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(metric,axis=0),axis=1))]
    station=np.linspace(0,dist[-1],int(np.ceil(dist[-1]/10))+1)
    line=np.column_stack([np.interp(station,dist,p) for p in metric.T])
    filt=ndimage.gaussian_filter1d(line,35,axis=0,mode='nearest')
    fade=np.minimum(1,np.minimum(station,station[-1]-station)/1400.)
    line+=fade[:,None]*(filt-line)
    tangent=np.gradient(line,axis=0)
    normal=tangent[:,::-1]*[-1,1]/np.linalg.norm(tangent,axis=1)[:,None]
    bend=140*np.sin(2*np.pi*station/6800+.45*np.sin(station/2500))+38*np.sin(2*np.pi*station/1820)
    return (line+normal*(fade*bend)[:,None])/step

def wet_distance(wet,sea,dy,dx):
    """D8 travel distance on the actual connected water footprint to any sea recipient."""
    ids=np.full(wet.shape,-1,np.int32)
    ids[wet]=np.arange(wet.sum()); rows,cols=np.where(wet)
    fr=[];to=[];cost=[]
    for v,u in OFFSETS:
        yy=rows+v;xx=cols+u;good=(yy>=0)&(xx>=0)&(yy<wet.shape[0])&(xx<wet.shape[1])
        pos=np.flatnonzero(good);pos=pos[wet[yy[pos],xx[pos]]]
        fr.append(ids[rows[pos],cols[pos]]);to.append(ids[yy[pos],xx[pos]])
        cost.append(np.full(len(pos),np.hypot(v*dy,u*dx)))
    graph=csr_matrix((np.concatenate(cost),(np.concatenate(fr),np.concatenate(to))),shape=(len(rows),len(rows)))
    travel=dijkstra(graph,directed=False,indices=ids[sea],min_only=True)
    assert np.isfinite(travel).all(),'The watered river is disconnected'
    return travel

def hill_height(dry,wet,stage,grade,ns,ew):
    """Integrate positive hill slopes along in-valley paths from fixed river-bank stages."""
    active=dry|wet
    ids=np.full(active.shape,-1,np.int32)
    ids[active]=np.arange(active.sum(),dtype=np.int32)
    r,c=np.where(active);source=len(r)
    slope=np.zeros(active.shape);slope[dry]=grade
    fr=[np.full(wet.sum(),source,np.int32)];to=[ids[wet]];cost=[stage[wet]]
    for v,u in OFFSETS:
        rr=r+v;cc=c+u;ok=(rr>=0)&(cc>=0)&(rr<active.shape[0])&(cc<active.shape[1])
        ix=np.flatnonzero(ok);ix=ix[dry[rr[ix],cc[ix]]]
        y,x=r[ix],c[ix];h,j=rr[ix],cc[ix]
        target=slope[h,j];bank=wet[y,x]
        step_grade=np.where(bank,.5*target,.5*(slope[y,x]+target))
        length=np.hypot(v*ns,u*.5*(ew[y]+ew[h]))
        fr.append(ids[y,x]);to.append(ids[h,j]);cost.append(length*step_grade+.20*bank)
    g=csr_matrix((np.concatenate(cost),(np.concatenate(fr),np.concatenate(to))),shape=(source+1,source+1))
    heights=dijkstra(g,directed=True,indices=source)[:source]
    assert np.isfinite(heights).all()
    surface=np.full(active.shape,np.nan);surface[active]=heights
    assert np.array_equal(surface[wet],stage[wet])
    return surface

def make(z,p,tr,pitch_limit=50.,half_width=12000.):
    a,b,c,d=p['native_bbox'];step=np.array(p['spacing_km'])*1000
    lat_n,lon_w=tr.latlon(a-.5,b-.5);lat_s,_=tr.latlon(c-.5,b-.5)
    sy,sx=np.ceil(np.max([tr.step_km(lat_n),tr.step_km(lat_s),tr.step_km(max(lat_s,min(0,lat_n)))],axis=0)*1000/pitch_limit).astype(int)
    rr=a-.5+(np.arange((c-a)*sy)+.5)/sy
    cc=b-.5+(np.arange((d-b)*sx)+.5)/sx
    ry=np.floor(rr+.5).astype(int)-a;cx=np.floor(cc+.5).astype(int)-b
    latitude=tr.latlon(rr,b)[0];longitude=tr.latlon(a,cc)[1]
    dy,dx=step/[sy,sx];pitch=tr.step_km(latitude)[1]*1000/sx
    valid=z['valid'][np.ix_(ry,cx)]
    mouth=z['route'][-1]
    sea_box=(ry[:,None]+a==mouth[0])&(cx[None,:]+b==mouth[1])
    line=curve(z['route'],step)
    ir=np.floor((line[:,0]-a+.5)*sy).astype(int);ic=np.floor((line[:,1]-b+.5)*sx).astype(int)
    ink=np.zeros_like(valid);ink[ir,ic]=True
    distance=ndimage.distance_transform_edt(~ink,sampling=[dy,dx])
    # Preserve actual protected native terrain on both sides of bends.
    waterway=(valid|sea_box)&(distance<=max(120.,1.7*pitch_limit))
    watercomp,_=ndimage.label(waterway,structure=np.ones((3,3)))
    end=watercomp[ir[-1],ic[-1]];assert end>0
    wet=watercomp==end
    assert wet[ir[0],ic[0]],'A protected terrain feature interrupts the candidate course'
    sea=wet&sea_box
    domain=valid&(distance<=half_width)
    labels,_=ndimage.label(domain|wet,structure=np.ones((3,3)))
    domain=labels==labels[ir[-1],ic[-1]];dry=domain&~wet
    travel=wet_distance(wet,sea,dy,dx)
    left,nearest=ndimage.distance_transform_edt(~wet,sampling=[dy,dx],return_indices=True)
    stage=np.full(wet.shape,np.nan);stage[wet]=travel
    length=stage[ir[0],ic[0]]
    assert length>100000
    # R20 mainland datum at the source and 30 m incision, plus a trial 2 m
    # wetted depth at that source. Downstream water grade reaches exact sea level.
    head=p['source_design_plain_m']-30+2
    stage[wet]*=head/length
    wh=stage[tuple(nearest)];ny,nx=np.where(dry)
    r=rr[ny];s=cc[nx]
    loc=np.array([r-a,s-b])
    base=ndimage.map_coordinates(z['expected_plain_m'],loc,order=1,mode='nearest')
    env=ndimage.map_coordinates(z['envelope_m'],loc,order=1,mode='nearest')
    axis=np.array(p['axis']);north,east=r*step[0]/1000,s*step[1]/1000
    along=north*axis[0]+east*axis[1];across=-north*axis[1]+east*axis[0]
    phase=2*np.pi*(across/45.+.26*np.sin(along/42.))
    fin=fin_rise(phase,.18*env,.35*env)
    lateral=left[dry]
    # A 12 km half-width agrees with the registered P9 incised valley. Fine
    # flutes turn downslope and vary with local hill height and distance from water.
    t=np.minimum(1,lateral/12000.)
    height_scale=np.maximum(2.,base+fin-wh[dry])
    flute=(.052*np.sin(along*1.83+.75*np.sin(across*.94))+
           .024*np.sin(across*6.5+.72*np.sin(along*3.4))+
           .008*np.sin(along*24.3+across*17.12))
    radial_grade=np.maximum(.0015,2*height_scale*(1-t)/12000.)
    surface=hill_height(dry,wet,stage,radial_grade*(1+flute),dy,pitch)
    rec=raw_receivers(surface,domain&~sea,dy,pitch)
    pits=np.count_nonzero(domain&~sea&(rec<0));changes=0;max_raise=0.
    assert pits==0,'A solved slope lost its strict descent on the stored grid'
    assert np.all(rec[domain&~sea]>=0)
    assert (rec[wet&~sea]>=0).all() and wet.ravel()[rec[wet&~sea]].all(),'Water spills across its bank'
    # Water centres lie at most 120 m from the signed fine axis. Ease the bed up
    # toward both banks. Preserve down-river deepening to the marine receiving face.
    depth=np.maximum(.25,(2.+2*(1-np.minimum(1,travel/length)))*(1-np.minimum(1,distance[wet]/(120.+.5*pitch_limit))**2))
    terrain=np.where(dry,surface,np.nan);terrain[wet]=stage[wet]-depth
    code=np.full(domain.shape,255,np.uint8)
    for i,(v,u) in enumerate(OFFSETS):
        ix=np.flatnonzero(domain&~sea)
        matched=rec.ravel()[ix]-ix==v*domain.shape[1]+u
        code.ravel()[ix[matched]]=i
    code[sea]=8
    assert (code[domain]<9).all()
    frame=dict(H=len(rr),W=len(cc),lat_n=float(lat_n),lon_w=float(lon_w),dlat_deg=float(latitude[0]-latitude[1]),
        dlon_deg=float(longitude[1]-longitude[0]),sub_y=int(sy),sub_x=int(sx),min_east_pitch_m=float(pitch.min()),
        max_east_pitch_m=float(pitch.max()),south_pitch_m=float(dy))
    assert max(frame['max_east_pitch_m'],dy)<=pitch_limit+.000001
    sourcebox=(ry[:,None]+a==z['route'][0,0])&(cx[None,:]+b==z['route'][0,1])
    return dict(terrain_m=terrain,water_surface_m=stage,receiver_code=code,latitude=latitude,longitude=longitude,
                route_native=line[::10],coarse_route=z['route'],head_fine_yx=np.array([ir[0],ic[0]])),dict(
        frame=frame,reach_m=float(length),source_water_m=float(stage[ir[0],ic[0]]),wet_cells=int(wet.sum()),
        dry_cells=int(dry.sum()),marine_cells=int(sea.sum()),src_basin_dry_cells=int(np.sum(dry&z['source'][np.ix_(ry,cx)])),
        source_native_dry=int((dry&sourcebox).sum()),unsolved_pits=int(pits),grade_lifts=changes,max_lift_m=max_raise,
        terrain_min_max_m=[float(terrain[dry].min()),float(terrain[dry].max())],
        start_end=[z['route'][0].tolist(),mouth.tolist()],half_width_m=half_width)
