"""Fresh fjord axis, native taper, receiving-water distance and stamp density."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_fjord_source_v1 as adapter
import carrand_source_context_v1 as context
import inspect_carrand_source_support_v1 as reader
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_fjord_geometry_v1.json'


def smoothstep(t):
    t = np.clip(t, 0., 1.); return t*t*(3.-2.*t)


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    support = load_json(paths['support']); geom = load_json(paths['provinces']); h, w = support['native_shape']
    dy, dx = geom['dy_km'], geom['dx_km']; px = (dy+dx)/2.
    gy, gx = adapter.metric_rows(paths['transform'], paths['erosion_metric'], (h, w))
    reg = support['complete_regions']
    if len(reg) != 1 or reg[0]['district_label'] != 1:
        raise ValueError('Scope requires the certified single LP district')
    axis = adapter.snapped_axis(lambda: adapter.district_points(paths['partition'], paths['districts'], 1), gy, gx, reg[0]['cells'])
    active = [r for r in support['windows'] if r['fjord_stage_pending']]
    if [r['id'] for r in active] != ['osul_shore']:
        raise ValueError('Unexpected active fjord windows')
    dens, peak = adapter.density_windows(paths['partition'], (h, w), 15./px, [r['bbox'] for r in active])
    records = []; checks = []
    for win, density in zip(active, dens):
        b = win['bbox']; py, pxx = max(128, int(np.ceil(150./dy))+2), max(128, int(np.ceil(150./dx))+2)
        box = [max(0, b[0]-py), min(h, b[1]+py), max(0, b[2]-pxx), min(w, b[3]+pxx)]
        cls = reader.member_crops(paths['partition'], 'cls', [box])[0]
        lake = reader.member_crops(paths['partition'], 'lake_id', [box])[0]
        district = reader.member_crops(paths['districts'], 'lp', [box])[0]
        water = np.isin(cls, (0, 1, 2)) | (lake > 0); nonreg = ~water & (district == 0)
        sy, sx = slice(b[0]-box[0], b[1]-box[0]), slice(b[2]-box[2], b[3]-box[2])
        s = families.payload(win); regmask = s['region'] > 0
        omitted_km = min((b[0]-box[0]+1)*dy, (box[1]-b[1]+1)*dy, (b[2]-box[2]+1)*dx, (box[3]-b[3]+1)*dx)
        if nonreg.any():
            d = ndi.distance_transform_edt(~nonreg, sampling=(dy, dx))[sy, sx]
            taper = np.where(regmask, smoothstep(d/150.), 0.).astype(np.float32)
        else:
            taper = regmask.astype(np.float32)
        dpix, (ny, nx) = ndi.distance_transform_edt(~water, return_indices=True)
        maximum = float(dpix[sy, sx].max()); omitted_px = min(b[0]-box[0]+1, box[1]-b[1]+1, b[2]-box[2]+1, box[3]-b[3]+1)
        yy, xx = np.mgrid[b[0]:b[1], b[2]:b[3]]
        dwat = np.hypot((yy-(ny[sy, sx]+box[0]))*gy[yy], (xx-(nx[sy, sx]+box[2]))*gx[yy]).astype(np.float32)
        checks.append(dict(check=win['id']+'_complete_taper_support', passed=omitted_km > 150., omitted_cell_lower_bound_km=omitted_km))
        checks.append(dict(check=win['id']+'_complete_nearest_water', passed=maximum < omitted_px, max_distance_px=maximum, omitted_cell_lower_bound_px=omitted_px))
        t = np.where(regmask, adapter.coordinate_t(axis, gy, gx, b), 0.).astype(np.float32)
        out = report.with_name(win['id']+'_fjord_geometry.npz')
        with out.open('xb') as f:
            np.savez_compressed(f, region=s['region'], eligible_fjord=s['eligible_fjord'], t=t, w=taper,
                water_distance_km=dwat, stamp_density_normalized=density/max(peak, 1e-6), native_bbox=np.array(b, np.int32))
        records.append(dict(id=win['id'], bbox=b, halo_bbox=box, t_min_max=[float(t[regmask].min()), float(t[regmask].max())],
            taper_min_max=[float(taper[regmask].min()), float(taper[regmask].max())],
            payload=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
    for k, p in paths.items():
        checks.append(dict(check='unchanged_'+k, passed=file_identity(p)['sha256'] == cfg['inputs'][k]['sha256']))
    out = report.with_name('CARRAND_FJORD_GEOMETRY_v1.json')
    write_new_json(out, dict(inputs=cfg['inputs'], axis=axis, stamp_density_global_max=peak, stamp_density_sigma_px=15./px,
        windows=records, checks=checks, scope='Complete-region snapped profile and certified native taper/water distance; full-native stamp density. No fjord uplift yet.',
        fresh_stage_c_complete=False, terrain_adopted=False))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        geometry=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(adapter.__file__),
        Path(context.__file__), Path(reader.__file__), Path(families.__file__), Path(adapter.geometry.__file__), Path(adapter.metric.__file__))))
