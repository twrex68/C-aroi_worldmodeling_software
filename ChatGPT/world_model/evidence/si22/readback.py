"""Independent saved-tile checks for the Corprey interior correction."""
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles
from interior import ROUND, E, grid, input_tiles, original_region, output, read, save, score, sources, inventoried
from verify import route_controls, check_section


def same(a,b):
    return a.shape==b.shape and a.dtype==b.dtype and a.tobytes()==b.tobytes()


def run(out):
    _,chart,sonar,_,rc = sources()
    _,classes,lakes,parent,path,_,route = route_controls()
    targets = {v['m']:v['z_m'] for v in inventoried(E/'bh21','measure_r2/out/PROFILE.json')}
    holes = {tuple(v['xy_center']) for v in inventoried(E/'sl22','missing_r2/out/MISSING.json')['bins']}
    previous = inventoried(E/'ff22','check_r1/out/VERIFY.json')
    base, built = E/'ff22/build_r1/out', ROUND/'build_r1/out'
    manifest = read(built/'JOINS.json')
    assert manifest['null_fields_exact'] and len(manifest['records'])==len(input_tiles())==2
    results = {}
    shared = None
    for rec,oldrec in zip(manifest['records'],input_tiles()):
        f,m = tiles.read_tile(built/rec['file'])
        old,om = tiles.read_tile(base/oldrec['file'])
        assert rec['tile_id']==oldrec['tile_id']
        for folder,record,fields in ((base,oldrec,old),(built,rec,f)):
            assert tiles.verify_committed(folder,record,sorted(fields))==(True,'ok')
        binding = m.pop('shelf_interior')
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
            np.testing.assert_allclose(value,previous['fixtures'][n]['face']['all']['after'][key],rtol=0,atol=1e-12)
        oldbed = old['shelf_bed_m']
        full = valid & np.isfinite(sonar)
        historic = original_region(f,m,sonar,rc,s,t)
        assert np.all(historic<=full)
        # Exclude earlier H14187 face, shelf-center and axial control pixels too.
        test = full.copy()
        test[rc(5*p,np.r_[face_t[[0,-1]],np.arange(5)*p])] = False
        test[rc(2.5*p,2*p)] = False
        test[rc(137.,0.)] = False
        sections = binding['sections']
        stations = [v['station_m'] for v in sections]
        assert stations==[3*p+1,4*p+1] and binding['zero_at_along_m']==[2.5*p,5*p]
        assert binding['zero_at_across_m']==0
        knots = [2.5*p,*stations,5*p]
        zone = valid & (s>knots[0]) & (s<knots[-1])
        assert same(bed[~zone],oldbed[~zone])
        left = np.searchsorted(knots,s[zone])-1
        along_fraction = (s[zone]-np.take(knots,left))/(np.take(knots,left+1)-np.take(knots,left))
        rows = [np.zeros(zone.sum())]
        for section in sections:
            r,c = np.array(section['rc']).T
            assert (valid[r,c]&np.isfinite(sonar[r,c])).all()
            test[r,c] = False
            order = np.argsort(np.r_[t[r,c],0.])
            samples = np.r_[sonar[r,c]-oldbed[r,c],0.][order]
            lateral = np.r_[t[r,c],0.][order]
            rows.append(np.interp(t[zone],lateral,samples))
            assert np.interp(0.,lateral,samples)==0.
        rows.append(np.zeros(zone.sum()))
        indices = np.arange(zone.sum())
        rows = np.array(rows)
        rebuilt = oldbed[zone]+(1-along_fraction)*rows[left,indices]+along_fraction*rows[left+1,indices]
        np.testing.assert_allclose(bed[zone],rebuilt,rtol=0,atol=1e-12)
        samples = dict(original_strips=historic, original_strips_withheld=historic&test,
                       whole_sonar_interior=full,whole_sonar_withheld=test)
        scores = {name:{k:score(a,sonar,mask,s,t) for k,a in [('before',oldbed),('after',bed)]}
                  for name,mask in samples.items()}
        for key in ('n','max_abs_m','rmse_m'):
            assert scores['original_strips']['before'][key]==previous['fixtures'][n]['taper_area_sonar']['after'][key]
        shelf = {k:a for k,a in f.items() if k.startswith('shelf_')}
        if shared is not None:
            assert all(same(a,shared[k]) for k,a in shelf.items())
        shared = shelf
        results[n] = dict(interior=scores,masked=int(missing.sum()),supported=int(valid.sum()),stage_cells=stage,
                          face=face_scores,new_controls=sum(len(v['rc']) for v in sections),
                          controls_per_section=[len(v['rc']) for v in sections],
                          changed_wet_bins=int((bed[valid]!=oldbed[valid]).sum()))
    assert set(results)=={'120','240'}
    save(out/'VERIFY.json',dict(verified=True,shelf_fields_identical=True,route=route,fixtures=results))

if __name__=='__main__':
    run(output())
