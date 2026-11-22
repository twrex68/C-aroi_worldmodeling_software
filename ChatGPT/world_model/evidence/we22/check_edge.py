"""Independent saved-tile checks for the outer wet-edge correction."""
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles
from wet_edge import D, E, grid, inputs, output, read, save, score, sources, inventoried
from verify import route_controls, check_section


def same(a,b):
    return a.shape==b.shape and a.dtype==b.dtype and a.tobytes()==b.tobytes()


def run(out):
    _,chart,sonar,_,rc = sources()
    _,classes,lakes,parent,path,_,route = route_controls()
    targets = {v['m']:v['z_m'] for v in inventoried(E/'bh21','measure_r2/out/PROFILE.json')}
    holes = {tuple(v['xy_center']) for v in inventoried(E/'sl22','missing_r2/out/MISSING.json')['bins']}
    previous = inventoried(E/'sw22','check_r1/out/VERIFY.json')
    base, built = E/'sw22/build_r1/out', D/'build_r1/out'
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
        binding = m.pop('outer_wet_edge')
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
        region = valid & (s>=3*p) & (s<4*p) & (t>3*p) & (t<3.5*p)
        assert same(bed[~region],oldbed[~region])
        r,c = np.array(binding['rc']).T
        expected_rc = rc(np.array([3*p+1,3.5*p]),np.full(2,3.5*p-1))
        np.testing.assert_array_equal([r,c],expected_rc)
        assert len(set(zip(r,c)))==2 and (region[r,c]&full[r,c]).all()
        np.testing.assert_allclose(bed[r,c],sonar[r,c],rtol=0,atol=1e-12)
        along = s[region]
        width = t[region]-3*p
        edge_profiles = [(sonar[y,x]-oldbed[y,x])*width/(t[y,x]-3*p) for y,x in zip(r,c)]
        first,second = s[r,c]
        w1 = np.clip((second-along)/(second-first),0,1)
        w2 = np.minimum(np.clip((along-first)/(second-first),0,1),np.clip((4*p-along)/(4*p-second),0,1))
        np.testing.assert_allclose(bed[region],oldbed[region]+w1*edge_profiles[0]+w2*edge_profiles[1],rtol=0,atol=1e-12)
        heldout = full.copy()
        heldout[rc(5*p,np.r_[face_t[[0,-1]],np.arange(5)*p])] = False
        heldout[rc(2.5*p,2*p)] = False
        heldout[rc(137.,0.)] = False
        for section in m['shelf_interior']['sections']:
            heldout[tuple(np.array(section['rc']).T)] = False
        heldout[tuple(np.array(m['shoreward_edge']['rc']).T)] = False
        assert heldout.sum()==previous['fixtures'][n]['interior']['heldout']['after']['n']
        heldout[r,c] = False
        masks = dict(full=full,heldout=heldout,strip=region&full,strip_heldout=region&heldout)
        scores = {name:{k:score(a,sonar,mask,s,t) for k,a in [('before',oldbed),('after',bed)]}
                  for name,mask in masks.items()}
        assert scores['full']['before']==previous['fixtures'][n]['interior']['full']['after']
        worst_y,worst_x = np.unravel_index(np.argmax(np.where(full,abs(oldbed-sonar),-1)),sonar.shape)
        assert heldout[worst_y,worst_x]
        original_peak_after = float(bed[worst_y,worst_x]-sonar[worst_y,worst_x])
        shelf = {k:a for k,a in f.items() if k.startswith('shelf_')}
        if shared is not None:
            assert all(same(a,shared[k]) for k,a in shelf.items())
        shared = shelf
        results[n] = dict(interior=scores,masked=int(missing.sum()),supported=int(valid.sum()),stage_cells=stage,
                          face=face_scores,new_controls=len(r),original_peak_after_m=original_peak_after,
                          controls= binding, changed_without_sonar=int((region&~full).sum()),
                          changed_wet_bins=int((bed[valid]!=oldbed[valid]).sum()))
    assert set(results)=={'120','240'}
    save(out/'VERIFY.json',dict(verified=True,shelf_fields_identical=True,route=route,fixtures=results))

if __name__=='__main__':
    run(output())
