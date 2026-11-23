"""Reopen the two native and fine fixtures against the source controls and the shelf profile."""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from mouth import D,E,RF,geom,metric,checked,sources,output,read,save


def run(out,native=D/'build_r1/out',fine=D/'build_r3/out',sea=D/'build_r2/out'):
    g,w,s=read(native/'GRADE.json'),read(fine/'WALLS.json'),read(sea/'SHELF.json')
    parent=np.load(sources()['parent'],mmap_mode='r')
    with np.load(sources()['partition']) as p:
        cls,lake=p['cls'],p['lake_id']
    def pits(z):
        footprint=np.ones((3,3),bool)
        footprint[1,1]=False
        return z<=ndimage.minimum_filter(z,footprint=footprint)
    results={}
    for n in (48,96):
        with np.load(native/f'mouth_{n}_off.npz') as off,np.load(native/f'mouth_{n}_on.npz') as on:
            y,x=off['origin_yx']
            src=parent[y:y+n,x:x+n]
            cc=cls[y:y+n,x:x+n]
            new=on['new_channel']
            oldwet=np.isin(cc,[0,1])
            protected=(lake[y:y+n,x:x+n]>0)|np.isin(cc,[2,3,4,5,7,9,10])
            guard=ndimage.binary_dilation((cc==2)|(cc==3)|(lake[y:y+n,x:x+n]>0),np.ones((3,3),bool),iterations=3)
            assert src.tobytes()==off['terrain_m'].tobytes() and not off['new_channel'].any()
            assert np.array_equal(oldwet,np.isfinite(off['marine_stage_m'])) and np.isnan(off['mouth_floor_m']).all()
            assert np.array_equal(cc,on['native_class']) and np.array_equal(protected,on['protected'])
            assert not (new&(protected|guard|oldwet)).any()
            assert 0<new.sum()<=g['channel_cells']
            if n==96:
                assert new.sum()==g['channel_cells']
            assert np.all(on['terrain_m'][~new]<=src[~new]) and np.all(on['terrain_m'][new]==0)
            np.testing.assert_array_equal(on['terrain_m'][protected|oldwet],src[protected|oldwet])
            assert np.array_equal(np.isfinite(on['mouth_floor_m']),new) and np.all(on['mouth_floor_m'][new]==-170)
            wet=oldwet|new
            assert np.array_equal(np.isfinite(on['marine_stage_m']),wet) and np.all(on['marine_stage_m'][wet]==0)
            f,o=(tuple(np.array(g['crossing'][k])-[y,x]) for k in ('fjord_cell','ocean_cell'))
            lab,_=ndimage.label(wet)
            old,_=ndimage.label(oldwet)
            assert lab[f]==lab[o]!=0 and old[f]!=old[o]
            new_pits=(~wet)&(cc>3)&pits(on['terrain_m'])&~pits(src)
            land_boundary=ndimage.binary_dilation(new,np.ones((3,3),bool))&~wet
            results[n]=dict(opened=int(new.sum()),changed_dry=int((on['terrain_m'][~wet]!=src[~wet]).sum()),
                new_interior_dry_pits=int(new_pits[1:-1,1:-1].sum()),adjacent_bank_nodes=int(land_boundary.sum()),
                bank_p50_m=float(np.median(on['terrain_m'][land_boundary])),bank_max_m=float(on['terrain_m'][land_boundary].max()),
                original_max_opening_m=float(src[new].max()))
    with np.load(native/'mouth_48_on.npz') as small,np.load(native/'mouth_96_on.npz') as large:
        for key in ('new_channel','terrain_m','marine_stage_m','mouth_floor_m','protected','native_class'):
            np.testing.assert_array_equal(small[key],large[key][24:-24,24:-24])
    with np.load(native/'mouth_96_on.npz') as ref:
        ref_cls,ref_new,offset=ref['native_class'],ref['new_channel'],ref['origin_yx']
    center=np.array(w['chart_center_yx'])
    matrix=np.array(w['native_to_along_across_m'])
    # Build independent physical boundary segments from each wet pixel's dry
    # neighbors and use a midpoint tree to find the exact nearest candidate.
    segments=[]
    wet=(ref_cls<=1)|ref_new
    for y,x in zip(*np.where(wet)):
        for dy,dx in ((1,0),(0,-1),(-1,0),(0,1)):
            q=y+dy,x+dx
            if not (0<=q[0]<96 and 0<=q[1]<96) or wet[q]:
                continue
            mid=np.array([y+dy*.5,x+dx*.5])+offset-center
            half=np.array([dx,dy])*.5
            segments.append(np.vstack([mid-half,mid+half])@matrix)
    edges=np.array(segments)
    mids=edges.mean(axis=1)
    tree=cKDTree(mids)
    radius=float(np.linalg.norm(edges[:,1]-edges[:,0],axis=1).max()/2)+100.00001
    verified={}
    for km in (16,24):
        with np.load(fine/f'sill_{km}.npz') as t:
            for key in ('stage','land','channel','bed'):
                np.testing.assert_array_equal(t[key+'_50'][::5,::5],t[key+'_250'])
            levels={}
            for pitch in (50,250):
                bed,stage=t[f'bed_{pitch}'],t[f'stage_{pitch}']
                mask=t[f'channel_{pitch}']
                yy,xx=np.indices(bed.shape)
                xy=np.stack([xx*pitch-km*500,yy*pitch-km*500],axis=-1)
                iy,ix=np.floor(xy@np.linalg.inv(matrix)+center-offset+.5).astype(int).transpose(2,0,1)
                assert np.array_equal(mask,ref_new[iy,ix]) and np.array_equal(np.isfinite(stage),wet[iy,ix])
                assert np.array_equal(np.isfinite(bed),mask) and np.all(stage[np.isfinite(stage)]==0)
                points=xy[mask]
                distances=np.full(len(points),100.)
                for j,indices in enumerate(tree.query_ball_point(points,radius)):
                    if not indices:
                        continue
                    a,b=edges[indices,0],edges[indices,1]
                    v=b-a
                    u=np.clip(((points[j]-a)*v).sum(axis=1)/(v*v).sum(axis=1),0,1)
                    distances[j]=min(100.,float(np.linalg.norm(points[j]-a-u[:,None]*v,axis=1).min()))
                np.testing.assert_allclose(bed[mask],-1.7*distances,atol=1e-8,rtol=0)
                floor=bed==-170
                labels,_=ndimage.label(floor)
                inner=labels[floor & ndimage.binary_dilation(ref_cls[iy,ix]==1)]
                outer=labels[floor & ndimage.binary_dilation(ref_cls[iy,ix]==0)]
                traverse=bool(np.intersect1d(inner,outer).size)
                levels[pitch]=dict(wet_cells=int(np.isfinite(stage).sum()),bed_cells=int(mask.sum()),
                    flat_cells=int(floor.sum()),wall_cells=int((mask&~floor).sum()),floor_reaches_both_waters=traverse)
            verified[km]=levels
    with np.load(fine/'sill_16.npz') as small,np.load(fine/'sill_24.npz') as large:
        for key in small.files:
            pitch=int(key.split('_')[-1])
            pad=4000//pitch
            np.testing.assert_array_equal(small[key],large[key][pad:-pad,pad:-pad])
    with np.load(sea/'profile_50.npz') as a,np.load(sea/'profile_250.npz') as b:
        for t in (a,b):
            assert t['fixed_control'].sum()==2 and np.all(t['fixed_control'][[0,-1]])
            assert np.isnan(t['control_only_bed_m'][1:-1]).all()
            assert t['bed_m'][0]==w['outlet_face_bed_m']==-170 and t['bed_m'][-1]==s['shelf_m']
            assert np.all(np.diff(t['bed_m'])>=0)
        np.testing.assert_array_equal(a['bed_m'][:-1:5],b['bed_m'][:-1])
    archive=checked(RF/'bathymetry_20260922_v7/bathymetry_v7.npz',
        '1bd47102a29cfd85fbf81b8d345bcf9120c09a3f26012fcde51047d7f4b9386c')
    r,c=s['endpoint_world_rc']
    with np.load(archive) as z:
        assert not z['land'][r,c] and float(z['z_bed'][r,c])==s['shelf_m']
    route=np.array(s['route_yx'])
    iy,ix=np.rint(route[1:]).astype(int).T
    assert np.all(cls[iy,ix]==0)
    assert np.all(np.abs(np.diff(route[1:-1],axis=0)).sum(axis=1)==1)
    la,lo=geom.sheet_geom('lp').latlon(*route.T)
    dist=float(1000*metric.gc_km(la[:-1],lo[:-1],la[1:],lo[1:]).sum())
    assert abs(dist-s['distance_m'][-1])<1e-7
    save(out/'VERIFY.json',dict(verified=True,native=results,walls=verified,matched_inner_extent=True,
        offshore_path_m=dist,offshore_endpoint_m=s['shelf_m'],between_controls_supported=False))


if __name__=='__main__':
    run(output())
