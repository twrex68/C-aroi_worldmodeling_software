"""Test two sparse cross-sections inside the saved first shelf cell."""
import numpy as np
import cearoi_world_stitch_lib_v1 as tiles
from interior import E, grid, input_tiles, output, save, sources


def construct(f, m, sonar, s, t, rc, enabled):
    if not enabled:
        return f, m
    p = m['pitch_m']
    bed = f['shelf_bed_m']
    valid = f['shelf_bed_valid']
    result = bed.copy()
    start, first, second, end = 2.5*p, 3*p+1, 4*p+1, 5*p
    area = valid & (s>start) & (s<end)
    along, across = s[area], t[area]
    sections = []
    for station, low, high in [(first,start,second),(second,first,end)]:
        # One metre inside each native row puts the samples on its wet side.
        # Preserve the surveyed centerline. Use one observation per lateral half pitch.
        offsets = np.r_[-.5*p+1, np.arange(1,9)*p/2, 4.5*p-1]
        row, col = rc(station, offsets)
        available = valid[row,col] & np.isfinite(sonar[row,col])
        row, col = row[available], col[available]
        lateral = t[row,col]
        delta = sonar[row,col]-bed[row,col]
        knots = np.argsort(np.r_[0.,lateral])
        residual = np.interp(across,np.r_[0.,lateral][knots],np.r_[0.,delta][knots])
        weight = np.interp(along,[low,station,high],[0.,1.,0.])
        result[area] += weight * residual
        sections.append(dict(station_m=station, rc=np.column_stack((row,col)).tolist(),
                             across_m=lateral.tolist(), correction_m=delta.tolist()))
    counts = f['shelf_native_count'].ravel()
    sums = np.bincount(f['shelf_native_index'][valid], weights=result[valid], minlength=25)
    means = np.divide(sums,counts,out=np.full(25,np.nan),where=counts>0)
    fields = dict(f,shelf_bed_m=result,shelf_native_bed_m=means.reshape(5,5),
                  shelf_supported_mean_m=np.array([result[valid].mean()]))
    info = dict(m,shelf_interior=dict(source='H14187',sections=sections,
                zero_at_along_m=[start,end],zero_at_across_m=0.))
    return fields, info


def run(out):
    _,chart,sonar,_,rc = sources()
    base = E/'ff22/build_r1/out'
    records = []
    for rec in input_tiles():
        f,m = tiles.read_tile(base/rec['file'])
        assert tiles.verify_committed(base,rec,sorted(f)) == (True,'ok')
        _,_,s,t = grid(m,chart,sonar.shape)
        null,meta = construct(f,m,sonar,s,t,rc,False)
        assert meta==m and all(null[k].tobytes()==a.tobytes() for k,a in f.items())
        fixed,info = construct(f,m,sonar,s,t,rc,True)
        info['shelf_interior']['input_sha256'] = rec['file_sha256']
        records.append(tiles.write_tile(out,rec['tile_id'],fixed,info,sorted(fixed)))
    save(out/'JOINS.json',dict(records=records, null_fields_exact=True))

if __name__=='__main__':
    run(output())
