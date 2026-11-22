"""Use the adjacent shallow return to predict the named bin on a two-bin footprint."""
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

from survey import E, inputs, output, save, sources


def correct(f, m, sonar, rc, enabled):
    if not enabled:
        return f, m
    bed = f['shelf_bed_m']
    valid = f['shelf_bed_valid']
    row,col = rc(140.01,2.45)
    assert valid[row,col] and np.isfinite(sonar[row,col])
    image = bed.copy()
    # Two one-metre survey cells touch at a corner on the positive side of the axis.
    fit_r,fit_c = row+1,col-1
    assert valid[fit_r,fit_c] and np.isfinite(sonar[fit_r,fit_c])
    lift = sonar[fit_r,fit_c]-bed[fit_r,fit_c]
    image[[row,fit_r],[col,fit_c]] += lift
    counts = f['shelf_native_count'].ravel()
    sums = np.bincount(f['shelf_native_index'][valid],weights=image[valid],minlength=25)
    means = np.divide(sums,counts,out=np.full(25,np.nan),where=counts>0)
    data = dict(f,shelf_bed_m=image,shelf_native_bed_m=means.reshape(5,5),
                shelf_supported_mean_m=np.array([image[valid].mean()]))
    meta = dict(m,near_axis_pair=dict(source='H14187',rc=[int(fit_r),int(fit_c)],
                bed_m=float(sonar[fit_r,fit_c]),target_rc=[int(row),int(col)],cell_count=2,cell_area_m2=1))
    return data,meta


def run(out):
    _,_,sonar,_,rc = sources()
    base = E/'bs22/build_r2/out'
    rows = []
    for rec in inputs():
        f,m = tiles.read_tile(base/rec['file'])
        assert tiles.verify_committed(base,rec,sorted(f))==(True,'ok')
        null,meta = correct(f,m,sonar,rc,False)
        assert meta==m and all(null[k].tobytes()==a.tobytes() for k,a in f.items())
        fixed,meta = correct(f,m,sonar,rc,True)
        meta['near_axis_pair']['input_sha256'] = rec['file_sha256']
        rows.append(tiles.write_tile(out,rec['tile_id'],fixed,meta,sorted(fixed)))
    save(out/'JOINS.json',dict(records=rows,null_fields_exact=True))

if __name__=='__main__':
    run(output())
