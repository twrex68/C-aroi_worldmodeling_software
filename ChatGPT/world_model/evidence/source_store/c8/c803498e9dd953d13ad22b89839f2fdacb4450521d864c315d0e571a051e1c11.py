"""Whole-native source-positive membership from verified fields and sign bounds.

This is before Saral fixed controls and Stage D saddle/pre-growth preparation.
Complete numeric source fields remain necessary before terrain evolution.
"""
import ast
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members, Components
from export_carrand_global_pass_release_v1 import writer

PROFILE = PKG/'profiles/carrand_initial_source_domain_v2.json'


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    docs = {k: read(cfg['inputs'][k]) for k in ('upper', 'eligibility', 'release', 'holes', 'carried_1', 'carried_2')}
    for key in ('margin_verified', 'hole_verified', 'range_verified_1', 'range_verified_2', 'eligibility_replay', 'pass_verified'):
        assert read(cfg['inputs'][key])['passed'], key
    source_text = (ROOT/cfg['inputs']['source']['path']).read_text(encoding='utf-8')
    driver_text = (ROOT/cfg['inputs']['driver']['path']).read_text(encoding='utf-8')
    # Bound source rules, not a numerical substitute for missing height fields.
    required = ('u[lone_c] = 0.15 + 0.85 * pl ** 1.5',
        'u[hill_c] = 0.3 * (0.15 + 0.85 * ph)',
        'u[upl_all] = np.clip(u[upl_all], 1e-4, None)',
        'lem_extra = hole_enc & (cls == 12)', 'lem_extra = lem_extra | upl_all',
        'protect[pc_] = False', 'for fld in (acc, dm, k, zs):')
    assert all(s in source_text for s in required)
    assert 'DOMAIN_CLS = (4, 5, 6, 11)' in driver_text and 'GROUP_PX = 4' in driver_text
    args = read(cfg['inputs']['args'])['sheets']['lp']['stageC']['args']
    assert '--canyons' not in args and '--release-upland-passes' in args
    margin_indices = []; margin_positive = []; zero_indices = []
    for key in ('margin_1', 'margin_2'):
        a = arrays(read(cfg['inputs'][key])['payload'])
        assert np.isfinite(a['u_shape']).all()
        ordinary = ~a['hole_enclosed']; ids = a['native_index'][ordinary]
        positive = a['u_shape'][ordinary] > 0
        margin_indices.append(ids); margin_positive.append(positive); zero_indices.append(ids[~positive])
    mi = np.concatenate(margin_indices); mp = np.concatenate(margin_positive); zi = np.concatenate(zero_indices)
    del a, margin_indices, margin_positive, zero_indices
    assert len(mi) == 686820 and len(zi) == 14820 and np.all(np.diff(mi) > 0)
    hp = arrays(read(cfg['inputs']['hole_fields'])['payload'])
    assert len(hp['hole_native_index']) == 11756 and (hp['hole_u_shape'] > 0).all()
    del hp
    refs = dict(positive=docs['eligibility']['payloads']['prepass_upland'], old=docs['upper']['payload'],
        labels=docs['release']['payloads']['provisional'], holes=docs['holes']['payloads']['membership'])
    for r in refs.values(): assert file_identity(ROOT/r['path'])['sha256'] == r['sha256']
    lut = arrays(docs['release']['payloads']['classification'])
    source = Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'], 'cls'),
        lake_id=(ROOT/cfg['inputs']['partition']['path'], 'lake_id'), protect=(ROOT/cfg['inputs']['aux']['path'], 'protect'),
        labels=(ROOT/refs['labels']['path'], 'provisional_pass_component')))
    packed = Members(dict(positive=(ROOT/refs['positive']['path'], 'packed_prepass_upland'),
        old=(ROOT/refs['old']['path'], 'packed_initial_source_domain_upper'), holes=(ROOT/refs['holes']['path'], 'packed_hole_enclosed'), failed=(ROOT/cfg['inputs']['failed_payload']['path'], 'packed_initial_source_domain')))
    h, w = source.shape; z13 = np.load(ROOT/cfg['inputs']['z13']['path'], mmap_mode='r', allow_pickle=False)
    assert z13.shape == (h, w)
    wins = [docs[k] for k in ('carried_1', 'carried_2')]; boxes = [r['bbox'] for r in wins]
    crops = [np.zeros((b[1]-b[0], b[3]-b[2]), bool) for b in boxes]; builder = Components(w, boxes)
    def domain(v, origin):
        cls = v['cls']; held = ((v['protect'] & np.uint8(0xbf)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (v['lake_id'] > 0)
        released = lut['released_final_id'][lut['provisional_to_final'][v['labels']]]
        margin = np.zeros(cls.shape, bool)
        i, j = np.searchsorted(mi, [origin*w, (origin+len(cls))*w])
        margin.ravel()[mi[i:j]-origin*w] = mp[i:j]
        out = ((~held) & (np.isin(cls, (4, 5, 6)) | margin | (v['holes'] & np.isin(cls, (11, 12))))) | v['positive'] | released
        return out, held, released
    yy, xx = np.mgrid[-4:5, -4:5]; disk = yy*yy+xx*xx <= 16
    buf = None; origin = consumed = 0; total = removed = added = 0; finite_raw = True; repaired = unexpected = 0; hole_classes = {}
    zero_overrides = np.zeros(len(zi), bool); zero_included = np.zeros(len(zi), bool)
    raw_counts = {str(k): 0 for k in (4, 5, 6)}
    payload = report.parent/'CARRAND_INITIAL_SOURCE_DOMAIN_v2.npz'
    with ExitStack() as stack:
        stream = writer(stack, payload, 'packed_initial_source_domain', (h, w//8), 'uint8')
        for y in range(0, h, 64):
            stop = min(h, y+64); lo = max(0, y-4); hi = min(h, stop+4)
            if buf is not None: buf = {k: a[lo-origin:].copy() for k, a in buf.items()}
            origin = lo; more = source.rows(hi-consumed)
            more.update({k: np.unpackbits(a, axis=1, count=w, bitorder='little').astype(bool) for k, a in packed.rows(hi-consumed).items()})
            buf = more if buf is None else {k: np.concatenate((buf[k], more[k])) for k in buf}; consumed = hi
            mask, held, release = domain(buf, origin); sl = slice(y-origin, stop-origin); core = mask[sl]; old = buf['old'][sl]
            total += int(core.sum()); removed += int((old & ~core).sum()); added += int((core & ~old).sum())
            failed = buf['failed'][sl]; changed = core ^ failed
            expected_repair = buf['holes'][sl] & (buf['cls'][sl] == 11) & ~held[sl] & ~buf['positive'][sl]
            repaired += int(changed.sum()); unexpected += int((changed ^ expected_repair).sum()) + int((failed & ~core).sum())
            values, counts = np.unique(buf['cls'][sl][buf['holes'][sl]], return_counts=True)
            for value, count in zip(values, counts): hole_classes[str(int(value))] = hole_classes.get(str(int(value)), 0) + int(count)
            for klass in (4, 5, 6): raw_counts[str(klass)] += int(((buf['cls'][sl] == klass) & ~held[sl]).sum())
            finite_raw &= bool(np.isfinite(z13[y:stop][np.isin(buf['cls'][sl], (5, 6))]).all())
            i, j = np.searchsorted(zi, [y*w, stop*w]); local = zi[i:j]-y*w
            zero_overrides[i:j] = (buf['positive'][sl] | release[sl]).ravel()[local]
            zero_included[i:j] = core.ravel()[local]
            near = ndi.binary_dilation(mask, structure=disk)[sl]; zero = np.zeros(core.shape, np.float32)
            builder.add(near, y, zero, zero); stream.write(np.packbits(core, axis=1, bitorder='little').tobytes())
            for b, crop in zip(boxes, crops):
                ya, yb = max(y, b[0]), min(stop, b[1])
                if ya < yb: crop[ya-b[0]:yb-b[0]] = core[ya-y:yb-y, b[2]:b[3]]
    source.close(); packed.close(); stats, labels = builder.finish([0, h, 0, w]); by_id = {r['label']: r for r in stats['records']}
    checks = dict(only_failed_class11_hole_omission_repaired=unexpected == 0, initial_domain_subset_of_v4=added == 0, all_raw_lone_hill_elevations_finite=finite_raw,
        every_zero_margin_accounted=np.array_equal(zero_overrides, zero_included),
        removed_exactly_unoverridden_zero_margins=removed == int((~zero_overrides).sum()),
        all_positive_range_cells_present=raw_counts['4'] == 2075984)
    targets = []
    for row, crop, groups in zip(wins, crops, labels):
        a = arrays(row['payload']); dom = ~a['protect'] & (a['u_shape'] > 0) & (np.isin(a['cls'], (4, 5, 6, 11)) | a['lem_extra'])
        checks[row['id']+'_every_saved_source_domain_bit_exact'] = np.array_equal(dom, crop)
        for ident in (100, 103, 108):
            own = (a['lone_stamp_label'] == ident) & dom
            if not own.any(): continue
            ids = np.unique(groups[own]); assert len(ids) == 1 and ids[0] > 0
            r = by_id[int(ids[0])]; b = r['bbox']
            seed = np.argwhere(own)[0] + np.array([row['bbox'][0], row['bbox'][2]])
            targets.append(dict(lone=ident, initial_source_group=int(ids[0]), dilated_group_cells=r['px'],
                dilated_group_bbox=b, seed_native_yx=seed.tolist(),
                source_rectangle_with_24_cell_buffer=[max(0,b[0]-24),min(h,b[1]+24),max(0,b[2]-24),min(w,b[3]+24)]))
        del a
    checks['three_contact_targets_present'] = sorted(t['lone'] for t in targets) == [100, 103, 108]
    checks['targets_share_initial_source_group'] = len({t['initial_source_group'] for t in targets}) == 1
    assert all(checks.values()), checks
    ledger = report.parent/'CARRAND_ZERO_MARGIN_LEDGER_v2.npz'
    with ledger.open('xb') as f: np.savez_compressed(f,native_index=zi,later_positive_upland=zero_overrides,initial_domain=zero_included)
    out = report.parent/'CARRAND_INITIAL_SOURCE_DOMAIN_v2.json'
    write_new_json(out, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_shape=[h,w],
        initial_source_domain_cells=total, removed_from_v4=removed, added_to_v4=added, repaired_v1_class11_hole_cells=repaired, hole_classes=hole_classes,
        raw_unprotected_stamp_cells=raw_counts, zero_margin_cells=len(zi), zero_margin_overridden=int(zero_overrides.sum()),
        zero_margin_still_excluded=int((~zero_overrides).sum()), dilated_group_cells=stats['pixels'], initial_source_groups=stats['n_components'],
        groups=[dict(label=r['label'],cells=r['px'],bbox=r['bbox'],first=r['first']) for r in stats['records']],targets=targets,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        ledger=dict(path=ledger.relative_to(ROOT).as_posix(),**file_identity(ledger)),
        sign_invariants=dict(raw_lone_min_before_fabric=.15,raw_hill_min_before_fabric=.045,fabric_multiplier_min=.76,upland_clip_min=.0001),
        scope='Initial source-positive domain under the bound C29 rules, before Saral fixed controls and Stage D saddle/pre-growth preparation. Verified original numeric range/margin/hole fields and exact later upland/pass membership replace conservative margin admission; raw lone/hill signs follow the original bounded formulas and finite source heights. Full expanded numeric values, finiteness of later fields, current fixed-control exclusions and prepared growth/fitting execution still require proof.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__ == '__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
