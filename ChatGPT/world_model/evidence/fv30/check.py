"""Read actual rasters at their stored geotransform; measure transects, fork connectivity and comparison sources."""
import numpy as np
from scipy import ndimage
from rasterio.windows import from_bounds
from scout import *
from world_model.obligations import declared

def reference(base):
    path=base/'v3_new_world/modeling/intermediates/rf1/etopo2022_windows_20260924_v1/norway_fjords.npz'
    assert file_identity(path)['sha256']=='65f16461dd830804e59f6c8677749c40fd51ad4be729022daaad20522a9fb3d2'
    with np.load(path) as z:dem=z['z'];lat=z['lat'];lon=z['lon']
    ocean=dem<0
    sea=ndimage.binary_propagation(np.pad(ocean[:,0:1],((0,0),(0,ocean.shape[1]-1))),mask=ocean)
    values=[]
    # All east-west through-sections with dry shoulders and at least five actual submerged samples.
    # Closely spaced ETOPO rows overlap. Equal support is retained in the LP comparison below.
    for iy in range(0,len(lat),3):
        pitch=111195.08*np.cos(np.deg2rad(lat[iy]))*abs(lon[1]-lon[0])
        y=dem[iy];mask=sea[iy];edges=np.r_[False,mask,False].astype(int)
        for lo,hi in zip(np.flatnonzero(np.diff(edges)==1),np.flatnonzero(np.diff(edges)==-1)):
            if lo==0 or hi==len(y) or hi-lo<5 or not 1550<=(hi-lo)*pitch<=5200:continue
            if y[lo-1]<0 or y[hi]<0:continue
            iz=lo+np.argmin(y[lo:hi])
            if min(iz-lo,hi-1-iz)<1:continue
            # Resolve shore crossings by interpolating the bracketing inland/wet ETOPO heights.
            l=lo-1+y[lo-1]/max(.01,y[lo-1]-y[lo]);r=hi-1-y[hi-1]/max(.01,y[hi]-y[hi-1])
            shoulder=-np.interp([iz+.68*(l-iz),iz+.68*(r-iz)],np.arange(lo-1,hi+1),y[lo-1:hi+1])
            values.append([lat[iy],lon[iz],(r-l)*pitch,pitch,*(shoulder/-y[iz])])
    data=np.asarray(values);assert len(data)>50
    return dict(source='NOAA ETOPO 2022 retained Norway window',sha256=file_identity(path)['sha256'],sections=len(values),
        width_m=[float(data[:,2].min()),float(data[:,2].max())],source_pixel_width_m=np.percentile(data[:,3],[0,50,100]).tolist(),
        shoulder_depth_ratio_p10_p50_p90=np.percentile(data[:,4:],[10,50,90]).tolist(),
        scope='West-boundary sea-connected cuts, 5+ native wet cells, 1.55–5.20 km selection, every third source row. Coarse shape reference only.')

def crossing(mask,z,at):
    if not mask[at]:return None
    l=np.flatnonzero(~mask[:at]);r=np.flatnonzero(~mask[at+1:])
    if not len(l) or not len(r):return None
    lo,hi=l[-1]+1,at+r[0]
    if hi-lo<5:return None
    bed=z[lo:hi+1];centre=lo+int(np.argmin(bed))
    if min(centre-lo,hi-centre)<1:return None
    shore=np.array([lo-.5,hi+.5]);pos=np.r_[lo-.5,np.arange(lo,hi+1),hi+.5]
    ratios=np.interp(centre+.68*(shore-centre),pos,np.r_[0,bed,0])/z[centre]
    return hi-lo+1,ratios

def run(a):
    base=Path(os.environ["CEAROI_ROOT"])
    declared.require_inside("lp",[0,0,7572,8192],root=base)
    candidates=sorted(HERE.glob('build_r*/out/BUILD.json'))
    rec=load_json(candidates[-1]);release=load_json(STORE/rec['release'])
    assert all(file_identity(STORE/path)==identity for path,identity in release['files'].items())
    current,candidate,restart=rec['paths'][:3]
    with rasterio.open(STORE/current) as left,rasterio.open(STORE/candidate) as right,rasterio.open(STORE/VRT) as master:
        assert left.transform==right.transform and left.crs==right.crs==master.crs and left.res==right.res==(50.,50.)
        win=from_bounds(*left.bounds,master.transform).round_offsets().round_lengths()
        old=left.read();new=right.read();assert np.array_equal(old,master.read(window=win))
        transform0=right.transform;crs=right.crs
    no=-9999.;wet=(new[1]!=no);ow=old[1]!=no
    assert (new[0,wet]<new[1,wet]).all() and (new[1,wet]==0).all()
    assert np.all((new[0,~wet]==no)|(new[0,~wet]>0))
    coords=~np.isfinite(new);assert not coords.any()
    with np.load(STORE/restart) as z:fields={k:z[k] for k in z.files}
    protected=fields['protected'];collar=fields['collar']
    assert np.array_equal(old[:,protected],new[:,protected]) and np.array_equal(old[:,collar],new[:,collar])
    assert np.all(protected[fields['native_marine']|fields['fresh']|fields['foreign_wins']])
    dims=wet.shape;r0,c0=transform0.f,transform0.c
    def pixels(xy):
        r=np.floor((r0-xy[:,1])/50).astype(int);c=np.floor((xy[:,0]-c0)/50).astype(int)
        valid=(r>=0)&(c>=0)&(r<dims[0])&(c<dims[1])
        return r.clip(0,dims[0]-1),c.clip(0,dims[1]-1),valid
    mark=rec['features'];named={q['id']:q for q in mark}
    root=named['LP_trunk_531']['i'];orange=named['LP_branch_o1605']['i'];red=named['LP_branch_LP_trunk_531_r2']['i']
    labels,n=ndimage.label(wet);safety=[]
    with np.load(STORE/PRO) as p:
        ids=[root,orange,red]
        lines=[fields[str(k)] for k in ids];fork=lines[1][0,1:3]
        assert np.linalg.norm(fork-lines[2][0,1:3])<.05
        dist=np.linalg.norm(lines[0][:,1:3]-fork,axis=1);assert dist.min()<.05
        rr,cc,ok=pixels(fork[None,:]);merged=labels[rr[0],cc[0]]
        assert ok[0] and merged>0
        for i,line in zip(ids,lines):
            ix0,ix1=p['feature_offsets'][i:i+2];original_xy=worldxy(NativeTransform.from_json(base/FRAME),crs,p['native_yx'][ix0:ix1])
            err=cKD(line[:,1:3],original_xy)
            assert max(err)<.002
            r,c,v=pixels(line[:,1:3]);ref=(v&ow[r,c]);assert ref.any()
            assert np.all(labels[r[ref],c[ref]]==merged)
            # The center bed from overlapping valleys can be deeper than the reference control.
            safety.append(dict(id=str(p['feature_id'][i]),source_vertices=len(err),maximum_source_knot_drift_m=float(max(err)),
                sampled_wet_axis_positions=int(ref.sum()),actual_fork_component=int(merged),
                center_depth_shortfall_p95_m=float(np.percentile(np.maximum(0,new[0,r[ref],c[ref]]-line[ref,3]),95))))
    # Compare the same real two-bank profiles on the registered trunk and orange axis at the finest support.
    rows=[];regional=[];crosses=np.arange(-6750,6751,50.)
    for name,path in zip(('main','orange','red side'),lines):
        for j in range(20,len(path)-20,25):
            tang=path[j+2,1:3]-path[j-2,1:3];tang/=np.linalg.norm(tang)
            normal=np.r_[-tang[1],tang[0]];xy=path[j,1:3]+crosses[:,None]*normal
            rr,cc,inside=pixels(xy);centre=len(crosses)//2
            if not inside[centre] or not wet[rr[centre],cc[centre]] or not ow[rr[centre],cc[centre]]:continue
            if protected[rr[centre],cc[centre]]:continue
            masks=[ow[rr,cc]&inside,wet[rr,cc]&inside];vals=[old[0,rr,cc],new[0,rr,cc]];details=[]
            # Normalize sampled depths on the coarser support of the ETOPO screening bank as well.
            # A 450 m line sample averages its nine 50 m grid stations and needs a majority-wet support.
            equivalent=[]
            for mask,zv in zip(masks,vals):
                mids=np.arange(centre%9,len(crosses),9);valid=(mids>=4)&(mids<len(crosses)-4);mids=mids[valid]
                samples=mids[:,None]+np.arange(-4,5);count=mask[samples].sum(axis=1)
                zm=np.sum(np.where(mask[samples],zv[samples],0),axis=1)/np.maximum(1,count)
                result=crossing(count>=5,zm,np.argmin(abs(mids-centre)))
                if result is None or not 1550<=450*result[0]<=5200:break
                equivalent.append(result[1].tolist())
            if len(equivalent)==2:regional.append(equivalent)
            for mask,bed in zip(masks,vals):
                left=np.flatnonzero(~mask[:centre]);right=np.flatnonzero(~mask[centre+1:])
                if not len(left) or not len(right):break
                l=left[-1]+.5;r=centre+right[0]+.5
                if min(centre-l,r-centre)<5 or -bed[centre]<40 or not inside[int(l)] or not inside[int(r)+1]:break
                sh=centre+.68*(np.r_[l,r]-centre)
                ratio=np.interp(sh,np.arange(len(crosses)),bed)/bed[centre]
                if max(ratio)>1.25 or min(ratio)<0:break
                details.append(dict(width_m=float((r-l)*50),shoulder_depth_ratio=ratio.tolist(),
                       axis_bed_m=float(bed[centre]),wet_bed_m=[None if not v else float(h) for h,v in zip(bed,mask)]))
            if len(details)==2:rows.append(dict(name=name,station_m=float(path[j,0]),xy=path[j,1:3].tolist(),cross_axis=normal.tolist(),profiles=details))
    assert rows and regional
    nr=reference(base)
    # Select a representative measured orange section, closest to the median shoulder-shape change.
    candidates=[q for q in rows if q['name']=='orange'] or rows
    changes=[np.mean(q['profiles'][0]['shoulder_depth_ratio'])-np.mean(q['profiles'][1]['shoulder_depth_ratio']) for q in candidates]
    best=candidates[int(np.argmin(abs(changes-np.median(changes))))]
    shape=[np.percentile([v for q in rows for v in q['profiles'][k]['shoulder_depth_ratio']],[10,50,90]).tolist() for k in range(2)]
    result=dict(status='PASS',release=rec['release'],grid=[*dims],source_control=safety,
         source_fork_xy=fork.tolist(),fork_floor_m=float(lines[1][0,3]),
         collar_equal=int(collar.sum()),protected_equal=int(protected.sum()),native_marine_held=int(fields['native_marine'].sum()),fresh_held=int(fields['fresh'].sum()),
         corners_proj=[list(transform0*(x,y)) for x,y in [(0,0),(dims[1],dims[0])]],
         source_sha_unchanged=(file_identity(STORE/VRT)['sha256']==rec['sources']['vrt_sha256']),
         native_raster_width_and_depth_sections=len(rows),common_shape_metric='depth at 68% of the way from axis to bank divided by axis depth',
         current_fraction_p10_p50_p90=shape[0],candidate_fraction_p10_p50_p90=shape[1],norway=nr,
         common_support=dict(pitch_m=450,paired_sections=len(regional),current_p10_p50_p90=np.percentile(np.asarray(regional)[:,0,:],[10,50,90]).tolist(),
              candidate_p10_p50_p90=np.percentile(np.asarray(regional)[:,1,:],[10,50,90]).tolist()),
         selected_section=best,projected_offsets_m=crosses.tolist(),wet_cells_added=int((wet&~ow).sum()),wet_cells_retired=int((ow&~wet).sum()),
         fork_coordinates_lat_lon=rec['latitude_longitude'])
    r,c,_=pixels(fork[None,:]);result['fork_actual_current_candidate_m']=[float(v[0,r[0],c[0]]) for v in (old,new)]
    assert result['source_sha_unchanged'];save(a.out/'CHECK.json',result)
def cKD(bank,targets):
    from scipy.spatial import cKDTree
    return cKDTree(bank).query(targets)[0]
if __name__=='__main__':dispatch(run)
