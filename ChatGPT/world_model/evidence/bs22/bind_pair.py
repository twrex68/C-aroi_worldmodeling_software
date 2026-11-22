"""Use the adjacent shallow return to predict the named bin on a two-bin footprint."""
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

from survey import E, inputs, output, save, sources


def correct(f, m, sonar, rc, enabled):
    if not enabled:
        return f, m
    bed = f['shelf_bed_m']
    valid = f['shelf_bed_valid']
    row,col = rc(139.65,37.46)
    assert valid[row,col] and np.isfinite(sonar[row,col])
    image = bed.copy()
    # The second shallow return is one survey cell west, at the same northing.
    west = col-1
    assert valid[row,west] and np.isfinite(sonar[row,west])
    image[row,west:col+1] += sonar[row,west]-bed[row,west]
    counts = f['shelf_native_count'].ravel()
    sums = np.bincount(f['shelf_native_index'][valid],weights=image[valid],minlength=25)
    means = np.divide(sums,counts,out=np.full(25,np.nan),where=counts>0)
    data = dict(f,shelf_bed_m=image,shelf_native_bed_m=means.reshape(5,5),
                shelf_supported_mean_m=np.array([image[valid].mean()]))
    meta = dict(m,sonar_bin=dict(source='H14187',rc=[int(row),int(west)],
                bed_m=float(sonar[row,west]),target_rc=[int(row),int(col)],footprint_m=[2,1]))
    return data,meta


def run(out):
    _,_,sonar,_,rc = sources()
    base = E/'we22/build_r1/out'
    rows = []
    for rec in inputs():
        f,m = tiles.read_tile(base/rec['file'])
        assert tiles.verify_committed(base,rec,sorted(f))==(True,'ok')
        null,meta = correct(f,m,sonar,rc,False)
        assert meta==m and all(null[k].tobytes()==a.tobytes() for k,a in f.items())
        fixed,meta = correct(f,m,sonar,rc,True)
        meta['sonar_bin']['input_sha256'] = rec['file_sha256']
        rows.append(tiles.write_tile(out,rec['tile_id'],fixed,meta,sorted(fixed)))
    save(out/'JOINS.json',dict(records=rows,null_fields_exact=True))

if __name__=='__main__':
    run(output())
