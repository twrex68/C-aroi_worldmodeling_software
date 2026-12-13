"""Independent steepest native routes, direct old-grid ties, and ground/water readback."""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

R=10512070.;DIR=((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1))

def downstream(z,valid,active,dx,dy,wetlinks):
    a=np.where(valid,z,np.nan);pad=np.pad(a,1,constant_values=np.nan);h,w=z.shape
    ids=np.arange(h*w,dtype=np.int32).reshape(h,w);rec=ids.copy();best=np.zeros(z.shape)
    for y,x in DIR:
        surface=pad[1+y:1+y+h,1+x:1+x+w];g=(a-surface)/np.hypot(y*dy,x*dx[:,None]);take=active&(g>best)
        if wetlinks and x and y:
            take&=np.isfinite(pad[1+y:1+y+h,1:1+w])&np.isfinite(pad[1:1+h,1+x:1+x+w])
        best[take]=g[take];rec[take]=ids[take]+y*w+x
    assert (best[active]>0.).all(),('unintended native local minimum',np.count_nonzero(active&(best==0)))
    return rec

def terminals(rec):
    end=rec.ravel()
    for _ in range(end.size.bit_length()):end=end[end]
    return end.reshape(rec.shape)

def area(mask,frame):
    rad=np.pi/180;top=frame.f+np.arange(mask.shape[0])*frame.e;bottom=top+frame.e
    return float(np.sum(mask.sum(axis=1)*(R*R*np.radians(frame.a)*(np.sin(top*rad)-np.sin(bottom*rad))))/1.e6)

def verify(z,water,original,oldstage,af,archive,base):
    wet=np.isfinite(water);land=np.isfinite(z)&~wet;marine=wet&(water==0);fresh=wet&~marine
    assert np.array_equal(archive['marine'],marine) and (z[wet]<water[wet]).all()
    assert not ((np.isfinite(z)|wet)&(np.isfinite(original)|np.isfinite(oldstage))).any()
    i,j,h,w=archive['site_box'];covered=np.isfinite(z[i:i+h,j:j+w]);assert covered.all() and int(land.sum())+int(wet[i:i+h,j:j+w].sum())==h*w
    lat=af.f+(np.arange(len(z))+.5)*af.e;dy=float(-af.e*np.pi/180*R);dx=af.a*np.pi/180*R*np.cos(np.radians(lat))
    stage=np.where(wet,water,np.where(land,z,np.where(np.isfinite(original),original,oldstage)));dry=land|np.isfinite(original);allgood=np.isfinite(stage)
    rec=downstream(stage,allgood,dry,dx,dy,False)
    stream=downstream(water,wet,fresh,dx,dy,True);rec[wet]=stream[wet];ends=terminals(rec)
    assert np.all((marine|(oldstage==0)).ravel()[ends[allgood]])
    # The original coast and restart must retain both physical and archived marine destinations.
    src=base['receiver'];arch=np.where(np.isfinite(base['land_height_m']),src,np.arange(src.size).reshape(src.shape));arch=terminals(arch)
    oldland=base['land_height_m'];pr=(slice(i,i+h),slice(j+w,j+w+src.shape[1]));nulls=np.isnan
    assert np.array_equal(oldland,original[pr],equal_nan=True) and np.array_equal(base['water_surface_m'],oldstage[pr],equal_nan=True)
    yy,xx=np.divmod(arch,src.shape[1]);assert np.array_equal(ends[pr],(yy+i)*z.shape[1]+j+w+xx)
    s=archive['signed_chainage_to_mouth_m'];line=archive['centerline_local_xy_m'];original_line=archive['original_local_xy_m'];cx,cy,mx,my=archive['geo']
    x=cx+line[:,0]/mx;y=cy+line[:,1]/my;row=(y-af.f)/af.e;col=(x-af.c)/af.a
    a=np.floor(row).astype(int);b=np.floor(col).astype(int);inside=(s>s[0]+100.)&(s<s[-1]-100.)
    assert np.all(wet[a[inside],b[inside]]),('axis interrupted',np.sum(~wet[a[inside],b[inside]]))
    check=inside&(s<-100.);stage_err=np.max(np.abs(water[a[check],b[check]]-archive['signed_stages_m'][check]))
    assert stage_err<.05,stage_err
    sea=inside&(s>=60.);assert np.all(water[a[sea],b[sea]]==0.)
    centers=np.unique((a[check]*z.shape[1]+b[check]));assert np.all(marine.ravel()[ends.ravel()[centers]])
    t=np.gradient(line,axis=0);normal=np.stack((-t[:,1],t[:,0]),axis=1)/np.linalg.norm(t,axis=1)[:,None]
    stations=np.flatnonzero((s>s[0]+500)&(s<-1250))[::4];widths=[]
    for station in stations:
        offsets=np.arange(-1000,1000.01,25.);xyz=line[station]+offsets[:,None]*normal[station];lon=cx+xyz[:,0]/mx;la=cy+xyz[:,1]/my
        rr=np.floor((la-af.f)/af.e).astype(int);cc=np.floor((lon-af.c)/af.a).astype(int);hits=wet[rr,cc];mid=len(hits)//2
        assert hits[mid] and not(hits[0] or hits[-1]);left=mid-1-np.flatnonzero(~hits[:mid][::-1])[0];right=mid+1+np.flatnonzero(~hits[mid+1:])[0]
        widths.append(float(offsets[right]-offsets[left]-25.))
    dryto=marine.ravel()[ends[land]]
    return dict(dry=int(land.sum()),parcel_wet=int(wet[i:i+h,j:j+w].sum()),fresh=int(fresh.sum()),sea=int(marine.sum()),
        land_to_river=int(dryto.sum()),land_to_east_coast=int((~dryto).sum()),visited_land_and_water=int(allgood.sum()),original_coast_fixed=int(src.size),
        terrain_joins_at_zero=int(len(np.unique(ends[land]))),fresh_ends=int(len(np.unique(ends[fresh]))),earth_radius_m=R,parcel_eastward_pitch_range_and_northward_m=[float(dx[i:i+h].min()),float(dx[i:i+h].max()),dy],
        full_product_pitch_extent_m=[float(min(dy,dx[np.any(np.isfinite(z),axis=1)].min())),float(max(dy,dx[np.any(np.isfinite(z),axis=1)].max()))],river_cross_section_count=len(widths),interior_wet_width_range_m=[min(widths),max(widths)],
        distinct_km2=dict(dry=area(land,af),water=area(wet,af),water_in_parcel=area(wet[i:i+h,j:j+w],af*__import__('affine').Affine.translation(j,i))),
        axis_readback_fresh_stations=int(check.sum()),axis_readback_ocean_stations=int(sea.sum()),axis_max_stage_error_m=float(stage_err),
        stage_m=[0.,float(np.max(water[fresh]))],depth_m=[float(np.nanmin(water-z)),float(np.nanmax(water-z))],
        max_primary_step_m=float(np.max(abs(z[i:i+h,j+w-1]-oldland[:,0]))),max_axis_displacement_m=float(np.max(np.linalg.norm(line-original_line,axis=1))),
        submerged_axis_depth_m=[float(np.min(water[a[check],b[check]]-z[a[check],b[check]])),float(np.max(water[a[check],b[check]]-z[a[check],b[check]]))],
        total_land=int(land.sum()),parcel_shape=[int(h),int(w)]),rec,ends
