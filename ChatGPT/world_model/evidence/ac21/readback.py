"""Verify the authored binding against the source trace and measure the first shelf footprint."""
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles
from bind import D,KS,ROOT,inventoried,output,read,save
from verify import route_controls,check_section


def main(out):
    rule=read(D/'CROSSING.json')
    index=read(D/'bind_r1/out/BOUND.json')
    assert index['rule_sha256']==tiles.sha256(D/'CROSSING.json')
    geo,cls,lake,z,path,_,route=route_controls()
    source=read(D.parent/'fq21/native_r2/out/BINDING.json')['sources']
    assert all(rule[k+'_sha256']==source[k]['sha256'] for k in ('parent','partition'))
    transform=ROOT/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
    assert tiles.sha256(transform)==rule['transform_sha256']
    assert np.array_equal(path[-2:],[rule['donor_yx'],rule['receiver_yx']])
    corner=np.mean(path[-2:],axis=0)
    assert np.array_equal(corner,rule['corner_yx'])
    latlon=geo.latlon(*corner)
    back=geo.inverse(*[np.array([v]) for v in latlon])
    np.testing.assert_allclose(np.ravel(back),corner,atol=1e-7,rtol=0)
    prior=inventoried(KS,'control_r1/out/CONTROL_TILES.json')['records']
    profile=inventoried(D.parent/'bh21','measure_r2/out/PROFILE.json')
    policy=read(ROOT/'ChatGPT/world_model/runbooks/nine_class_20261112/PRODUCTION_POLICY_DRAFT.json')
    ratio,rem=divmod(policy['marine']['coastal_and_shelf_spacing_m'],policy['land_spacing_m'])
    assert (ratio,rem)==(5,0)
    rows={}
    crops=[]
    for rec in index['records']:
        old=next(v for v in prior if v['tile_id']==rec['tile_id'])
        base,old_meta=tiles.read_tile(KS/'control_r1/out'/old['file'])
        f,m=tiles.read_tile(D/'bind_r1/out'/rec['file'])
        assert tiles.verify_committed(D/'bind_r1/out',rec,sorted(f))==(True,'ok')
        assert tiles.verify_committed(KS/'control_r1/out',old,sorted(base))==(True,'ok')
        binding=m.pop('authored_crossing')
        assert m==old_meta and binding['decision']==rule['decision'] and binding['source_tile_sha256']==old['file_sha256']
        assert binding['rule_sha256']==index['rule_sha256'] and binding['origin_native_yx']==corner.tolist()
        assert np.array_equal(m['origin_latlon'],latlon) and np.array_equal(m['origin_yx'],corner)
        assert set(f)==set(base) and all(f[k].dtype==base[k].dtype and f[k].shape==base[k].shape and
                     f[k].tobytes()==base[k].tobytes() for k in base)
        n=f['native_class'].shape[0]
        r,c=m['port_rc']
        assert (r,c)==(n//2,n//2)
        iy,ix=f['source_y'],f['source_x']
        assert np.array_equal(f['route_yx'],path) and np.array_equal(f['route_height_m'],z[tuple(path.T)])
        assert np.array_equal(f['parent_height_m'],z[iy,ix]) and np.array_equal(f['native_class'],cls[iy,ix])
        assert np.array_equal(f['lake_id'],lake[iy,ix])
        assert np.array_equal(np.column_stack((iy[r-1:r+1,c],ix[r-1:r+1,c])),path[-2:])
        assert m['stage_m']==rule['stage_m']==z[tuple(path[-1])]==0
        assert not f['kunis_with_control'][r-1,c] and f['kunis_with_control'][r,c]
        section=check_section(f,m,{p['m']:p['z_m'] for p in profile})
        # Shelf cells share the fixture grid origin and aggregate five native samples per axis.
        sy,sx=r//ratio,c//ratio
        a,b=sy*ratio,sx*ratio
        sl=np.s_[a:a+ratio,b:b+ratio]
        pitch=m['pitch_m']
        wet=(f['native_class'][sl]==0)&(f['lake_id'][sl]==0)
        lengths=f['support_m'][sl]
        section_area=float(np.nansum(lengths)*pitch)
        assert not np.any(np.isfinite(lengths)&~wet)
        crops.append([arr[sl].tobytes() for arr in (f['native_class'],f['marine_stage_m'],f['support_m'],f['bed_out_m'])])
        rows[n]=dict(crossing_port_rc=[r,c],stage_cells=section['wet_stage_cells'],bed_fall_m=section['fall_m'],
            bed_end_m=section['saved_bed_m'][-1],reach_m=section['axis_face_stations_m'][-1],
            shelf_rc=[sy,sx],wet_native_cells=int(wet.sum()),total_native_cells=int(wet.size),
            shelf_center_along_cross_m=[(a+ratio/2-r)*pitch,(b+(ratio-1)/2-c)*pitch],
            center_wet=bool(wet[ratio//2,ratio//2]),far_face_along_m=(a+ratio-r)*pitch,
            cross_limits_m=[(b-c-.5)*pitch,(b+ratio-c-.5)*pitch],section_strip_m2=section_area,
            wet_plan_area_m2=float(wet.sum()*pitch**2),verified_fields=len(base))
    assert set(rows)=={120,240} and crops[0]==crops[1]
    save(out/'VERIFY.json',dict(verified=True,authored_native_yx=corner.tolist(),latlon=list(latlon),
         route=route,identical_first_footprint=True,fixtures=rows))

if __name__=='__main__':
    main(output())
