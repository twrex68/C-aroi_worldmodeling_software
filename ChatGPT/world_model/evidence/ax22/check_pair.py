"""Independent saved-tile checks for the adjacent-bin correction."""
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles
from survey import D, E, grid, inputs, output, read, save, score, sources, inventoried
from verify import route_controls, check_section


def same(a,b):
    return a.shape==b.shape and a.dtype==b.dtype and a.tobytes()==b.tobytes()


def run(out):
    _,chart,sonar,uncertainty,rc = sources()
    _,classes,lakes,parent,path,_,route = route_controls()
    targets = {v['m']:v['z_m'] for v in inventoried(E/'bh21','measure_r2/out/PROFILE.json')}
    holes = {tuple(v['xy_center']) for v in inventoried(E/'sl22','missing_r2/out/MISSING.json')['bins']}
    previous = inventoried(E/'bs22','check_r2/out/VERIFY.json')
    base, built = E/'bs22/build_r2/out', D/'build_r1/out'
    manifest = read(built/'JOINS.json')
    assert manifest['null_fields_exact'] and len(manifest['records'])==len(inputs())==2
    results = {}
    shared = None
    for rec,oldrec in zip(manifest['records'],inputs()):
        f,m = tiles.read_tile(built/rec['file'])
        old,om = tiles.read_tile(base/oldrec['file'])
        assert rec['tile_id']==oldrec['tile_id']
        for folder,record,fields in ((base,oldrec,old),(built,rec,f)):
            assert tiles.verify_committed(folder,record,sorted(fields))==(True,'ok')
        binding = m.pop('near_axis_pair')
        assert m==om and binding['input_sha256']==oldrec['file_sha256']
        changed = {'shelf_bed_m','shelf_supported_mean_m','shelf_native_bed_m'}
        assert set(f)==set(old) and all(same(f[k],old[k]) for k in set(f)-changed)
        assert np.array_equal(path,f['route_yx']) and np.array_equal(f['route_height_m'],parent[tuple(path.T)])
        assert len(path)-1==6 and m['stage_m']==0
        for key,source in [('native_class',classes),('lake_id',lakes),('parent_height_m',parent)]:
            np.testing.assert_array_equal(f[key],source[f['source_y'],f['source_x']])
        stage = check_section(f,m,targets)['wet_stage_cells']
        x,y,s,t = grid(m,chart,sonar.shape)
        p = m['pitch_m']
        labels,valid,bed = f['shelf_native_index'],f['shelf_bed_valid'],f['shelf_bed_m']
        assert np.array_equal(np.isfinite(bed),valid) and np.isnan(bed[~valid]).all() and (bed[valid]<=0).all()
        missing = (labels>=0)&~valid
        assert set(zip(x[missing],y[missing]))==holes and missing.sum()==199 and valid.sum()==37300
        for i,j in np.ndindex(5,5):
            cells = valid & (labels==5*i+j)
            assert int(cells.sum())==f['shelf_native_count'][i,j]
            if cells.any():
                np.testing.assert_allclose(bed[cells].mean(),f['shelf_native_bed_m'][i,j],rtol=0,atol=1e-10)
            else:
                assert np.isnan(f['shelf_native_bed_m'][i,j])
        np.testing.assert_allclose(bed[valid].mean(),f['shelf_supported_mean_m'][0],rtol=0,atol=1e-12)
        face_t = f['shelf_face_across_m']
        face_z = sonar[rc(5*p,face_t)]
        face = f['shelf_face_bed_m']
        good_face = np.isfinite(face_z)
        assert np.array_equal(np.isfinite(face),good_face) and good_face.sum()==249
        face_err = face[good_face]-face_z[good_face]
        face_scores = dict(rmse_m=float(np.sqrt(np.mean(face_err**2))),max_abs_m=float(abs(face_err).max()))
        n = str(f['native_class'].shape[0])
        for key,value in face_scores.items():
            np.testing.assert_allclose(value,previous['fixtures'][n]['face'][key],rtol=0,atol=1e-12)
        oldbed = old['shelf_bed_m']
        full = valid & np.isfinite(sonar)
        r,c = binding['target_rc']
        fit_r,fit_c = binding['rc']
        assert fit_r==r+1 and fit_c==c-1
        focus = np.hypot(s-140.01,t-2.45)
        assert (r,c)==np.unravel_index(focus.argmin(),focus.shape)
        region = np.zeros_like(valid)
        region[r,c] = True
        region[fit_r,fit_c] = True
        assert full[region].all()
        assert (t[region] > np.sqrt(0.5)).all()  # even the farthest pixel corner stays off-axis
        np.testing.assert_allclose(bed[fit_r,fit_c],sonar[fit_r,fit_c],rtol=0,atol=1e-12)
        np.testing.assert_allclose(bed[r,c]-oldbed[r,c],sonar[fit_r,fit_c]-oldbed[fit_r,fit_c],rtol=0,atol=1e-12)
        assert same(bed[~region],oldbed[~region])
        neighbors = full & (focus>.5) & (focus<=1.5)
        ring = (oldbed-sonar)[neighbors]
        assert ring.size==8
        # Compare the 2 m SHOALS cell with its complete surveyed footprint if available.
        sonar_xy = np.array([x[r,c],y[r,c]])
        def checked_pack(name):
            folder = E/'sl22'
            file = folder/'gaps_r1/out'/name
            rel = file.relative_to(E.parents[2]).as_posix()
            row = next(a for a in read(folder/'checkpoint/RETENTION.json')['files'] if a['path']==rel)
            assert tiles.sha256(file)==row['sha256']
            return np.load(file)
        with checked_pack('shoals_native.npz') as pack:
            a,_,ox,_,e,oy = pack['transform']
            ij = (int(np.floor((sonar_xy[1]-oy)/e)),int(np.floor((sonar_xy[0]-ox)/a)))
            shoals_value = pack['z'][ij]
            xy = np.array([ox+(ij[1]+.5)*a,oy+(ij[0]+.5)*e])
        with checked_pack('pairs.npz') as pack:
            distances = np.linalg.norm(pack['sonar_xy']-xy,axis=1)
            nearest = float(distances.min())
            matched = bool(nearest<1e-6)
            pair = pack['sonar_heights'][distances.argmin()].tolist() if matched else None
        context = dict(fit_along_across_m=[float(s[fit_r,fit_c]),float(t[fit_r,fit_c])],lift_m=float(bed[fit_r,fit_c]-oldbed[fit_r,fit_c]),target_xy=sonar_xy.tolist(),shoals_cell_center_xy=xy.tolist(),
            shoals_navd88_m=float(shoals_value) if np.isfinite(shoals_value) else None,
            nearest_complete_pair_m=nearest, paired_shoals_navd88_and_mean_sonar_mllw_m=pair,
            sonar_uncertainty_m=float(uncertainty[r,c]), eight_neighbor_residuals_m=ring.tolist(),
            neighbor_median_prediction_error_m=float(oldbed[r,c]-np.median(ring)-sonar[r,c]))
        heldout = full.copy()
        heldout[rc(5*p,np.r_[face_t[[0,-1]],np.arange(5)*p])] = False
        heldout[rc(2.5*p,2*p)] = False
        heldout[rc(137.,0.)] = False
        for section in m['shelf_interior']['sections']:
            heldout[tuple(np.array(section['rc']).T)] = False
        heldout[tuple(np.array(m['shoreward_edge']['rc']).T)] = False
        heldout[tuple(np.array(m['outer_wet_edge']['rc']).T)] = False
        heldout[tuple(m['sonar_bin']['rc'])] = False
        assert heldout.sum()==previous['fixtures'][n]['interior']['heldout']['after']['n']
        heldout[fit_r,fit_c] = False
        masks = dict(full=full,heldout=heldout,neighbors=neighbors)
        scores = {name:{k:score(a,sonar,mask,s,t) for k,a in [('before',oldbed),('after',bed)]}
                  for name,mask in masks.items()}
        assert scores['full']['before']==previous['fixtures'][n]['interior']['full']['after']
        worst_y,worst_x = np.unravel_index(np.argmax(np.where(full,abs(oldbed-sonar),-1)),sonar.shape)
        assert (worst_y,worst_x)==(r,c) and heldout[r,c]
        original_peak_after = float(bed[worst_y,worst_x]-sonar[worst_y,worst_x])
        shelf = {k:a for k,a in f.items() if k.startswith('shelf_')}
        if shared is not None:
            assert all(same(a,shared[k]) for k,a in shelf.items())
        shared = shelf
        results[n] = dict(interior=scores,masked=int(missing.sum()),supported=int(valid.sum()),stage_cells=stage,
                          face=face_scores,new_controls=1,survey_context=context,original_peak_after_m=original_peak_after,
                          controls= binding, changed_without_sonar=int((region&~full).sum()),
                          changed_wet_bins=int((bed[valid]!=oldbed[valid]).sum()))
    assert set(results)=={'120','240'}
    save(out/'VERIFY.json',dict(verified=True,shelf_fields_identical=True,route=route,fixtures=results))

if __name__=='__main__':
    run(output())
