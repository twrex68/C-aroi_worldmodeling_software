"""Read both joined tiles and independently check their controls, masks and handoffs."""
import sys
from pathlib import Path
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

D=Path(__file__).resolve().parent
E=D.parent
sys.path.insert(0,str(E/'nj21'))
from join import inventoried,output,read,save
from verify import route_controls,check_section


def run(out):
    geo,cls,lake,z,path,_,route=route_controls()
    old=inventoried(E/'ac21','bind_r1/out/BOUND.json')['records']
    rule=inventoried(E/'ac21','CROSSING.json')
    origin=np.mean(path[-2:],axis=0)
    assert origin.tolist()==rule['corner_yx']
    targets={p['m']:p['z_m'] for p in inventoried(E/'bh21','measure_r2/out/PROFILE.json')}
    shore=targets[0]
    missing=inventoried(E/'sl22','missing_r2/out/MISSING.json')['bins']
    sl=inventoried(E/'sl22','gaps_r1/out/GAPS.json')
    h=inventoried(E/'hs22','verify_r2/out/READBACK.json')
    coords=inventoried(E/'sc21','support_r1/out/SUPPORT.json')
    vdatum=inventoried(E/'sl22','readback_r1/out/MLLW_to_NAVD88.json')
    offset=inventoried(E/'sl22','verify_r1/out/TIE.json')['offset_used_for_whole_overlap_m']
    src=E/'hs22/acquire_r5/out/nodes.npz'
    assert tiles.sha256(src)==h['nodes_sha256']
    with np.load(src) as pack:
        sonar=pack['elevation'].astype(float)
    box=inventoried(E/'hs22','acquire_r5/out/WINDOW.json')['box']
    wet_missing={(v['xy_center'][0],v['xy_center'][1]) for v in missing}
    records=read(D/'build_r1/out/JOINS.json')['records']
    assert len(records)==len(old)==2
    shared=None
    results={}
    for rec,base_rec in zip(records,old):
        assert rec['tile_id']==base_rec['tile_id']
        f,m=tiles.read_tile(D/'build_r1/out'/rec['file'])
        assert tiles.verify_committed(D/'build_r1/out',rec,sorted(f))==(True,'ok')
        base,bm=tiles.read_tile(E/'ac21/bind_r1/out'/base_rec['file'])
        assert tiles.verify_committed(E/'ac21/bind_r1/out',base_rec,sorted(base))==(True,'ok')
        new=m.pop('shelf_join')
        assert m==bm and new['source_tile']==base_rec['file_sha256']
        for name,val in base.items():
            assert f[name].shape==val.shape and f[name].dtype==val.dtype and f[name].tobytes()==val.tobytes(),name
        r,c=m['port_rc']
        pitch=m['pitch_m']
        n=f['native_class'].shape[0]
        assert new['shelf_rc']==[r//5,c//5] and m['origin_yx']==origin.tolist()
        assert np.array_equal(f['route_yx'],path) and np.array_equal(f['route_height_m'],z[tuple(path.T)])
        assert all(np.array_equal(f[name],control[f['source_y'],f['source_x']]) for name,control in
            [('native_class',cls),('lake_id',lake),('parent_height_m',z)])
        assert f['kunis_with_control'][r,c] and not f['kunis_with_control'][r-1,c]
        section=check_section(f,m,targets)
        assert m['stage_m']==rule['stage_m']==0 and z[tuple(path[-1])]==0
        axis=f['shelf_axis_station_m']
        beds=f['shelf_axis_bed_m']
        assert np.array_equal(axis[:4],section['axis_face_stations_m']) and np.array_equal(beds[:4],section['saved_bed_m'])
        ext=f['shelf_extension_faces_m']
        assert ext[0]==axis[3]==116 and ext[-1]==axis[-1]==5*pitch
        assert np.array_equal(f['shelf_extension_bed_m'],np.interp(ext,axis,beds))
        assert (np.diff(axis)>0).all() and (np.diff(beds)<0).all()
        assert np.isclose(f['support_m'][r+2,c]+np.diff(ext)[0],pitch,rtol=0,atol=1e-12)
        expected=np.array([section['saved_bed_m'][-1],sl['stations'][9]['shoals_z']-shore,float(vdatum['t_z'])-shore,
            h['line'][250]['bag_value']+offset-shore])
        np.testing.assert_allclose(beds[-4:],expected,rtol=0,atol=1e-12)
        assert np.isclose(f['shelf_center_bed_m'][0],h['center']['bag_value']+offset-shore)
        west,_,_,north=box
        assert [west,north]==new['bin_west_north']
        yy,xx=np.indices(sonar.shape)
        x,y=west+xx+.5,north-yy-.5
        x0,y0=coords['survey_origin_xy']
        dy,dx=coords['axis_rc_per_m']
        s=(x-x0)*dx-(y-y0)*dy
        t=(x-x0)*dy+(y-y0)*dx
        image=f['shelf_bed_m']
        used=f['shelf_bed_valid']
        labels=f['shelf_native_index']
        np.testing.assert_array_equal(used,np.isfinite(image))
        assert np.isnan(image[~used]).all() and (image[used]<=0).all()
        assert (image[used&(s>0)]<0).all()
        assert np.array_equal(image[used&(s==0)],np.array([m['stage_m']]))
        expected_labels=np.full(sonar.shape,-1,dtype=int)
        rows=[]
        for i,j in np.ndindex(5,5):
            if cls[f['source_y'][r+i,c+j],f['source_x'][r+i,c+j]]!=0 or f['lake_id'][r+i,c+j]:
                continue
            a=(i*pitch<=s)&(s<(i+1)*pitch)&((j-.5)*pitch<=t)&(t<(j+.5)*pitch)
            expected_labels[a]=i*5+j
            count=int(used[a].sum())
            mean=float(image[a&used].mean())
            assert count==f['shelf_native_count'][i,j] and abs(mean-f['shelf_native_bed_m'][i,j])<1e-10
            rows.append(dict(rc=[i,j],supported=count,total=int(a.sum()),mean_m=mean))
        np.testing.assert_array_equal(labels,expected_labels)
        assert not used[labels<0].any()
        gap=(labels>=0)&~used
        assert set(zip(x[gap],y[gap]))==wet_missing and used.sum()==37300
        mean=sum(v['supported']*v['mean_m'] for v in rows)/int(used.sum())
        assert abs(f['shelf_supported_mean_m'][0]-mean)<1e-10
        # Reconstruct the surface from source controls using two separate interpolation steps.
        def reference_at(st,cr):
            return sonar[int(np.floor(north-(y0-st*dy+cr*dx))),int(np.floor(x0+st*dx+cr*dy-west))]+offset-shore
        mid=2.5*pitch
        knots=np.arange(5)*pitch
        outer=np.array([reference_at(5*pitch,k) for k in knots])
        center_delta=reference_at(mid,2*pitch)-np.interp(mid,axis,beds)
        def expected_surface(st,cr):
            bridge_shape=np.interp(cr,[.5*pitch,2*pitch],[0.,center_delta])
            outer_shape=np.interp(cr,knots,outer)-beds[-1]
            delta=np.where(st<=mid,bridge_shape*st/mid,bridge_shape+(st-mid)/(5*pitch-mid)*(outer_shape-bridge_shape))
            return np.interp(st,axis,beds)+delta
        np.testing.assert_allclose(image[used],expected_surface(s[used],t[used]),rtol=0,atol=1e-12)
        face=f['shelf_face_bed_m']
        cr=f['shelf_face_across_m']
        expected_good=np.array([v['riegl'] or v['shoals'] or v['sonar'] for v in sl['face']])
        assert np.array_equal(cr,[v['t'] for v in sl['face']])
        assert np.array_equal(f['shelf_face_valid'],expected_good) and np.isnan(face[~expected_good]).all()
        np.testing.assert_allclose(face[expected_good],expected_surface(5*pitch,cr[expected_good]),rtol=0,atol=1e-12)
        residual=face[expected_good]-np.array([reference_at(5*pitch,k) for k in cr[expected_good]])
        def stats(v):
            return dict(n=len(v),mean_m=float(np.mean(v)),rmse_m=float(np.sqrt(np.mean(v*v))),max_abs_m=float(np.max(np.abs(v))))
        axial=np.arange(117,137)
        axial_res=np.interp(axial,axis,beds)-np.array([sl['stations'][i-116]['shoals_z']-shore for i in axial])
        joint=[dict(station_m=st,joined_bed_m=float(np.interp(st,axis,beds)),
                    selected_navd88=z0,shoals_navd88=sl['stations'][st-116]['shoals_z'],
                    shoals_minus_selected_m=sl['stations'][st-116]['shoals_z']-z0) for st,z0 in [(116,targets[116]),(137,float(vdatum['t_z']))]]
        saved={k:a for k,a in f.items() if k.startswith('shelf_')}
        if shared is not None:
            assert shared.keys()==saved.keys() and all(a.dtype==shared[k].dtype and a.shape==shared[k].shape and
                    a.tobytes()==shared[k].tobytes() for k,a in saved.items())
        shared=saved
        results[n]=dict(shelf_rc=new['shelf_rc'],stage_cells=section['wet_stage_cells'],original_fields_exact=len(base),
            wet_total=int((labels>=0).sum()),supported=int(used.sum()),masked=int(gap.sum()),subcells=rows,
            center_bed_m=float(f['shelf_center_bed_m'][0]),supported_mean_m=mean,
            face_supported=int(expected_good.sum()),face_missing_offsets_m=cr[~expected_good].tolist(),
            interface_residuals=joint,bridge_model_minus_shoals=stats(axial_res),face_model_minus_sonar=stats(residual))
    assert set(results)=={120,240}
    save(out/'VERIFY.json',dict(verified=True,shelf_fields_identical=True,route=route,fixtures=results))

if __name__=='__main__':
    run(output())
