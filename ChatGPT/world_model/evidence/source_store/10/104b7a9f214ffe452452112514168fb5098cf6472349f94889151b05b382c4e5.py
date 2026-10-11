"""Evaluate complete owner-range shape/carving for the certified gap receivers."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_gap_source_v1 as adapter
import carrand_source_context_v1 as context
import build_carrand_enclosed_holes_v1 as holes
import build_carrand_families_v1 as families
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import carrand_source_noise_v1 as noise_base
import cearoi_seeds_v1 as seeds
import cearoi_native_geom_v1 as geometry
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_gap_range_v1.json'


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    ctx = load_json(paths['gap_context']); prior_holes = load_json(paths['holes']); prefix = load_json(paths['prefix'])
    if len(ctx['complete_range_bounds']) != 1 or ctx['complete_range_bounds'][0]['range_id'] != 3:
        raise ValueError('Only the certified complete LP-R03 scope is supported')
    rr = ctx['complete_range_bounds'][0]; b = rr['bbox']; h, w = ctx['native_shape']
    box = [max(0, b[0]-64), min(h, b[1]+64), max(0, b[2]-64), min(w, b[3]+64)]
    stream = context.Members({'cls': (paths['partition'], 'cls'), 'lake_id': (paths['partition'], 'lake_id'), 'protect': (paths['aux'], 'protect')})
    classification, labels, filled = holes.scan(stream, [box], ctx['dy_km']*ctx['dx_km'], 1000.)
    fill = filled[0]; del labels, filled
    checks = [dict(check='complete_gap_classification_replayed', passed=classification['components'] == prior_holes['components'] and classification['accepted_labels'] == prior_holes['accepted_labels'])]
    cls = reader.member_crops(paths['partition'], 'cls', [box])[0]
    owner = reader.member_crops(paths['ranges'], 'owner', [box])[0]
    m = (cls == 4) & (owner == 3); del cls, owner
    if int(m.sum()) != rr['cells']:
        raise ValueError('Owner range was clipped')
    # A background border encloses all support connected to this range.
    lab, _ = ndi.label(m | fill, np.ones((3, 3), bool)); selected = np.unique(lab[m])
    edge = np.unique(np.concatenate((lab[0], lab[-1], lab[:, 0], lab[:, -1])))
    checks.append(dict(check='range_distance_support_enclosed', passed=not np.any(np.isin(selected, edge))))
    del lab
    z13 = np.load(paths['z13'], mmap_mode='r', allow_pickle=False)
    closed = ndi.grey_closing(np.array(z13[box[0]:box[1], box[2]:box[3]]), size=(9, 9)); del z13
    api = adapter.range_api(paths['source'])
    yy, xx, p, q, low = api['comp_norm_filled'](closed, m, fill)
    high = float(closed[m].max()); del closed, fill
    yy += box[0]; xx += box[2]
    ruled = {r['range_id']: r for r in load_json(paths['ruled'])['ranges'] if r['sheet'] == 'lp'}
    atlas = {r['range_id']: r for r in load_json(paths['atlas'])['sheets']['lp']['ranges']}
    code = ruled[3]['family_code']; cv = api['CARVE'][code]
    api.update(ys=yy, xs=xx, p=p, q=q, rid=3, code=code, ruled=ruled)
    exec(api['shape_equations'], api); uplift = api['s'].astype(np.float32)
    coords = sorted({(r['nearest_y'], r['nearest_x']) for r in ctx['points']})
    samples = []
    for y, x in coords:
        hits = np.flatnonzero((yy == y) & (xx == x))
        if len(hits) != 1:
            raise ValueError('Source point not in complete owner mask')
        i = hits[0]
        samples.append(dict(y=y, x=x, range_id=3, family=code, p=float(p[i]), q=float(q[i]),
                            u_before_fabric=float(uplift[i]), acc_crit_km2=cv[0], d_mult=cv[1]))
    del m, yy, xx, p, q, uplift, api
    api = adapter.range_api(paths['source'])
    axis = float(atlas[3].get('axis_bearing_deg', 0.)); bear = {'across': axis+90., 'along': axis}.get(cv[4], axis)
    px = (ctx['dy_km']+ctx['dx_km'])/2.
    anis = api['aniso_noise']((b[1]-b[0], b[3]-b[2]), bear, 20./px, cv[3] if cv[4] != 'none' else 1., seeds.rng(20260918, 'lp', 'uplift_field_v2', 'carve', 3))
    for s in samples:
        nz = anis[s['y']-b[0], s['x']-b[2]]
        s['anisotropic_noise'] = float(nz)
        s['k_mult'] = float(np.float32(cv[5])*np.float32(1.+cv[2]*np.clip(nz, -2., 2.)))
    del anis
    # Regenerate the original native fabric at receiver points and one already
    # verified native window, using the persisted whole-native moments.
    witness = next(r for r in prefix['windows'] if r['id'] == 'carrand_feature_shore')
    boxes = [[s['y'], s['y']+1, s['x'], s['x']+1] for s in samples]+[witness['bbox']]
    values = adapter.sample_normalized(prefix['fabric_noise'], boxes)
    err = float(np.max(np.abs(values[-1]-families.payload(witness)['fabric_clipped_2'])))
    checks.append(dict(check='native_fabric_random_access', passed=err <= 2e-6, max_abs_noise_units=err))
    with np.load(paths['structure'], allow_pickle=False) as f:
        coherence = f['coherence'].astype(np.float32)
    bits = reader.member_crops(paths['aux'], 'protect', boxes[:-1])
    g = geometry.NativeTransform.from_json(paths['transform'])
    envelope = np.float32(load_json(paths['v13_report'])['envelopes']['3'])
    for s, fab, bit in zip(samples, values, bits):
        coh = np.clip(families.block_lookup(coherence, np.array([s['y']]), np.array([s['x']])), 0., 1.)
        u = np.array([s['u_before_fabric']], np.float32)
        u *= 1.+.12*fab.ravel()*(.5+.5*coh)
        protected = bool(bit[0, 0] & np.uint8(0xBF))
        s.update(fabric=float(fab[0, 0]), coherence=float(coh[0]), source_protect=protected, u_after_fabric=float(u[0]) if not protected else 0.)
        if protected:
            s.update(k_mult=1., acc_crit_km2=0., d_mult=1.)
        lat, _ = g.latlon(np.array([s['y']], np.float64), np.array([s['x']], np.float64))
        taper = 1.-.15*np.clip((lat-55.)/(84.9-55.), 0., 1.)-.15*np.clip((-lat-60.)/(75.-60.), 0., 1.)
        s.update(latitude_deg=float(lat[0]), ceiling_m=float((envelope*taper).astype(np.float32)[0]))
    for k, path in paths.items():
        checks.append(dict(check='unchanged_'+k, passed=file_identity(path)['sha256'] == cfg['inputs'][k]['sha256']))
    out = report.with_name('CARRAND_GAP_RANGE_v1.json')
    write_new_json(out, dict(inputs=cfg['inputs'], samples=samples, complete_owner_cells=rr['cells'],
        complete_owner_bbox=b, processing_bbox=box, closed_z13_min_max_m=[low, high], checks=checks,
        family=code, front_bearing_deg=ruled[3]['front_bearing_deg'], axis_bearing_deg=axis,
        scope='Complete LP-R03 shape and anisotropic carving, sampled at the unrestricted nearest source; fresh Stage C is still incomplete.',
        fresh_stage_c_complete=False, terrain_adopted=False))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        source_range=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(adapter.__file__),
        Path(context.__file__), Path(holes.__file__), Path(families.__file__), Path(reader.__file__),
        Path(inventory.__file__), Path(noise_base.__file__), Path(seeds.__file__), Path(geometry.__file__))))
