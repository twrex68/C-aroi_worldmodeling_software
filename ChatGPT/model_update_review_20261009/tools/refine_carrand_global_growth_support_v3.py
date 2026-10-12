"""Tighten initial growth support with exact positive uplands and pass release."""
import ast
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members, Components
from export_carrand_global_pass_release_v1 import writer

PROFILE = PKG/'profiles/carrand_global_growth_support_v3.json'


def worker(report):
    cfg = load_json(PROFILE)
    for k, r in cfg['inputs'].items():
        assert file_identity(ROOT/r['path'])['sha256'] == r['sha256'], k
    docs = {k: read(cfg['inputs'][k]) for k in ('upper', 'eligibility', 'release', 'pass_verified', 'holes', 'carried_1', 'carried_2')}
    assert docs['pass_verified']['passed'] and docs['release']['all_pass_release_decisions_certified']
    refs = dict(positive=docs['eligibility']['payloads']['prepass_upland'], old=docs['upper']['payload'],
                labels=docs['release']['payloads']['provisional'])
    for r in refs.values(): assert file_identity(ROOT/r['path'])['sha256'] == r['sha256']
    lut = arrays(docs['release']['payloads']['classification'])
    allowed = set(docs['holes']['accepted_labels']); hole_boxes = [r[3:7] for r in docs['holes']['components'] if r[0] in allowed]
    source = Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'], 'cls'),
        lake_id=(ROOT/cfg['inputs']['partition']['path'], 'lake_id'), protect=(ROOT/cfg['inputs']['aux']['path'], 'protect'),
        labels=(ROOT/refs['labels']['path'], 'provisional_pass_component')))
    packed = Members(dict(positive=(ROOT/refs['positive']['path'], 'packed_prepass_upland'),
        old=(ROOT/refs['old']['path'], 'packed_initial_source_domain_upper')))
    h, w = source.shape; wins = [docs[k] for k in ('carried_1', 'carried_2')]; boxes = [r['bbox'] for r in wins]
    crops = [np.zeros((b[1]-b[0], b[3]-b[2]), bool) for b in boxes]; builder = Components(w, boxes)
    def possible(v, y):
        cls = v['cls']; held = ((v['protect'] & np.uint8(0xbf)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (v['lake_id'] > 0)
        pcol = lut['released_final_id'][lut['provisional_to_final'][v['labels']]]
        holes = np.zeros(cls.shape, bool)
        for b in hole_boxes:
            lo, hi = max(y, b[0]), min(y+len(cls), b[1])
            if lo < hi: holes[lo-y:hi-y, b[2]:b[3]] = True
        return (~held & (np.isin(cls, (4, 5, 6, 11)) | (holes & (cls == 12)))) | v['positive'] | pcol
    yy, xx = np.mgrid[-4:5, -4:5]; disk = yy*yy+xx*xx <= 16
    buf = None; origin = consumed = 0; total = removed = added = 0
    payload = report.parent/'CARRAND_GLOBAL_GROWTH_ENVELOPE_v3.npz'
    with ExitStack() as stack:
        stream = writer(stack, payload, 'packed_initial_source_domain_upper', (h, w//8), 'uint8')
        for y in range(0, h, 64):
            stop = min(h, y+64); lo = max(0, y-4); hi = min(h, stop+4)
            if buf is not None: buf = {k: a[lo-origin:].copy() for k, a in buf.items()}
            origin = lo; more = source.rows(hi-consumed)
            more.update({k: np.unpackbits(a, axis=1, count=w, bitorder='little').astype(bool) for k, a in packed.rows(hi-consumed).items()})
            buf = more if buf is None else {k: np.concatenate((buf[k], more[k])) for k in buf}; consumed = hi
            mask = possible(buf, origin); sl = slice(y-origin, stop-origin); core = mask[sl]; old = buf['old'][sl]
            total += int(core.sum()); removed += int((old & ~core).sum()); added += int((core & ~old).sum())
            near = ndi.binary_dilation(mask, structure=disk)[sl]; zero = np.zeros(core.shape, np.float32)
            builder.add(near, y, zero, zero); stream.write(np.packbits(core, axis=1, bitorder='little').tobytes())
            for b, crop in zip(boxes, crops):
                ya, yb = max(y, b[0]), min(stop, b[1])
                if ya < yb: crop[ya-b[0]:yb-b[0]] = core[ya-y:yb-y, b[2]:b[3]]
    source.close(); packed.close(); stats, labels = builder.finish([0, h, 0, w]); by_id = {r['label']: r for r in stats['records']}
    checks = dict(refined_initial_domain_subset_of_v2=added == 0); targets = []
    for row, crop, groups in zip(wins, crops, labels):
        a = arrays(row['payload']); dom = ~a['protect'] & (a['u_shape'] > 0) & (np.isin(a['cls'], (4, 5, 6, 11)) | a['lem_extra'])
        checks[row['id']+'_every_actual_domain_cell_covered'] = not bool((dom & ~crop).any())
        for ident in (100, 103, 108):
            own = a['lone_stamp_label'] == ident
            if not own.any(): continue
            group_ids = np.unique(groups[own]); assert len(group_ids) == 1 and group_ids[0] > 0
            r = by_id[int(group_ids[0])]; b = r['bbox']
            targets.append(dict(lone=ident, initial_upper_group=int(group_ids[0]), dilated_envelope_cells=r['px'],
                dilated_group_bbox=b, source_rectangle_with_24_cell_buffer=[max(0, b[0]-24), min(h, b[1]+24), max(0, b[2]-24), min(w, b[3]+24)],
                held_driver_pass_effect_excluded=True, exact_driver_group=False, complete_fit_groups_proven=False))
        del a
    checks['three_contact_targets_present'] = sorted(t['lone'] for t in targets) == [100, 103, 108]
    checks['targets_share_refined_initial_upper_group'] = len({r['initial_upper_group'] for r in targets}) == 1
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_GLOBAL_GROWTH_SUPPORT_v3.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_shape=[h, w],
        upper_source_domain_cells=total, removed_false_possible_cells=removed, added_cells=added,
        dilated_envelope_cells=stats['pixels'], global_upper_groups=stats['n_components'],
        groups=[dict(label=r['label'], cells=r['px'], bbox=r['bbox'], first=r['first']) for r in stats['records']], targets=targets,
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        array_schema=dict(member='packed_initial_source_domain_upper', packed_shape=[h, w//8], bitorder='little'),
        scope='Exact positive upland eligibility and certified full source-pass release tighten the initial upper domain. Whole-native held-pass effects cannot reach this northern component, by the independent pass proof and subset relation. Raw stamp/margin uplift zeros and enclosed-hole rectangles remain conservative. Fitting support and complete numeric source fields are still needed; no terrain driver ran.'))
    write_new_json(report, dict(passed=True, checks=checks, control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))


if __name__ == '__main__':
    local = Path(__file__).parent; seen = set(); queue = [Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:
                    seen.add(child); queue.append(child)
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
