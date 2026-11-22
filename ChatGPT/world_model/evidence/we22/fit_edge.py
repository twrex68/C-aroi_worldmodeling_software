"""Test an off-axis edge control in the native wet strip from 150 to 200 m."""
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles

from wet_edge import E, grid, inputs, output, save, sources


def correct(f, m, sonar, s, t, rc, enabled):
    if not enabled:
        return f, m
    p = m['pitch_m']
    start, stop = 3*p, 4*p
    inner, edge = 3*p, 3.5*p
    bed = f['shelf_bed_m']
    valid = f['shelf_bed_valid']
    area = valid & (s>=start) & (s<stop) & (t>inner) & (t<edge)
    # Choose controls on a fixed grid one metre inside the wet edge.
    # The shoreward end of this strip borders dry terrain.
    stations = np.array([start+1, 3.5*p])
    r,c = rc(stations, np.full(2,edge-1))
    assert (area[r,c] & np.isfinite(sonar[r,c])).all()
    # Fix the bed at the innermost offset of the edited strip. Derive both slopes from actual
    # sample positions, including their along-track offsets.
    slope = (sonar[r,c]-bed[r,c])/(t[r,c]-inner)
    dz = (t[area]-inner)*np.interp(s[area],np.r_[s[r,c],stop],np.r_[slope,0.])
    image = bed.copy()
    image[area] += dz
    counts = f['shelf_native_count'].ravel()
    sums = np.bincount(f['shelf_native_index'][valid],weights=image[valid],minlength=25)
    means = np.divide(sums,counts,out=np.full(25,np.nan),where=counts>0)
    data = dict(f,shelf_bed_m=image,shelf_native_bed_m=means.reshape(5,5),
                shelf_supported_mean_m=np.array([image[valid].mean()]))
    meta = dict(m,outer_wet_edge=dict(source='H14187',rc=np.column_stack((r,c)).tolist(),
                along_m=s[r,c].tolist(),across_m=t[r,c].tolist(),bed_m=sonar[r,c].tolist(),
                along_bounds_m=[start,stop],across_bounds_m=[inner,edge]))
    return data,meta


def run(out):
    _,chart,sonar,_,rc = sources()
    base = E/'sw22/build_r1/out'
    rows = []
    for rec in inputs():
        f,m = tiles.read_tile(base/rec['file'])
        assert tiles.verify_committed(base,rec,sorted(f))==(True,'ok')
        _,_,s,t = grid(m,chart,sonar.shape)
        null,meta = correct(f,m,sonar,s,t,rc,False)
        assert meta==m and all(null[k].tobytes()==a.tobytes() for k,a in f.items())
        fixed,meta = correct(f,m,sonar,s,t,rc,True)
        meta['outer_wet_edge']['input_sha256'] = rec['file_sha256']
        rows.append(tiles.write_tile(out,rec['tile_id'],fixed,meta,sorted(fixed)))
    save(out/'JOINS.json',dict(records=rows,null_fields_exact=True))

if __name__=='__main__':
    run(output())
