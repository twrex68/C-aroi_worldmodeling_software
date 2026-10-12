"""Independent original-equation pass release and held-support verification."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from inspect_carrand_source_support_v1 import member_crops

PROFILE = PKG/'profiles/carrand_global_pass_support_verified_v1.json'


def packed_crops(ref, member, boxes):
    assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    byte_boxes = [[b[0], b[1], b[2]//8, (b[3]+7)//8] for b in boxes]
    raw = member_crops(ROOT/ref['path'], member, byte_boxes)
    return [np.unpackbits(a, axis=1, bitorder='little')[:, b[2]-bb[2]*8:b[3]-bb[2]*8].astype(bool)
            for a, b, bb in zip(raw, boxes, byte_boxes)]


def original_selection(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    block = next(n for n in ast.walk(tree) if isinstance(n, ast.If) and ast.unparse(n.test).startswith('a.release_upland_passes'))
    pre = block.body[:5]
    assert [ast.unparse(n).split(' = ')[0] for n in pre] == ['upm_', 'near_', 'lab_p, n_p', 'ids_', 'ids_']
    select = block.body[5]; assert isinstance(select, ast.If)
    pc = select.body[0]; assert ast.unparse(pc).startswith('pc_ = np.isin(lab_p, ids_)')
    return compile(ast.Module(pre+[pc], []), str(path)+'[original-pass-selection]', 'exec')


def worker(report):
    cfg = load_json(PROFILE)
    for k, r in cfg['inputs'].items():
        assert file_identity(ROOT/r['path'])['sha256'] == r['sha256'], k
    release = read(cfg['inputs']['release']); held = read(cfg['inputs']['held']); upper = read(cfg['inputs']['upper'])
    for doc in (release, held):
        for ref in doc['payloads'].values():
            assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    checks = {}; h, w = release['native_shape']; radius = release['radius']
    boxes = [[max(0, r['bbox'][0]-radius), min(h, r['bbox'][1]+radius),
              max(0, r['bbox'][2]-radius), min(w, r['bbox'][3]+radius)] for r in release['components']]
    masks = {k: packed_crops(release['payloads'][k], 'packed_upland_'+k, boxes) for k in ('lower', 'upper')}
    classes = member_crops(ROOT/cfg['inputs']['partition']['path'], 'cls', boxes)
    code = original_selection(ROOT/cfg['inputs']['source']['path']); decisions = []; all_complete = all_match = True
    for r, b, cls, lo, hi in zip(release['components'], boxes, classes, masks['lower'], masks['upper']):
        fy, fx = divmod(r['first'], w); outcomes = []
        for upl in (lo, hi):
            env = dict(np=np, ndimage=ndimage, upl_type=upl.astype(np.uint8), cls=cls, PASS_NEAR_PX=radius)
            exec(code, env)
            label = env['lab_p'][fy-b[0], fx-b[2]]; own = env['lab_p'] == label
            all_complete &= label > 0 and int(own.sum()) == r['px']
            outcomes.append(bool(env['pc_'][own].all()))
        all_match &= outcomes == [r['selected_by_lower'], r['selected_by_upper']]
        decisions.append(dict(label=r['label'], lower=outcomes[0], upper=outcomes[1], source_pass_col=r['source_pass_col']))
    checks['all_51_original_class7_components_complete_in_oracle'] = all_complete and len(decisions) == 51
    checks['unmodified_C29_selection_reproduces_every_bound_decision'] = all_match
    checks['both_bounds_agree_for_every_component'] = all(r['lower'] == r['upper'] == r['source_pass_col'] for r in decisions)
    del classes, masks
    lut = arrays(release['payloads']['classification']); held_lut = arrays(held['payloads']['remap'])['provisional_to_final']
    primitive = Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'], 'cls'),
        lake_id=(ROOT/cfg['inputs']['partition']['path'], 'lake_id'), protect=(ROOT/cfg['inputs']['aux']['path'], 'protect'),
        released_labels=(ROOT/release['payloads']['provisional']['path'], 'provisional_pass_component'),
        held_labels=(ROOT/held['payloads']['provisional']['path'], 'provisional_held_pass_component')))
    bits = Members({k: (ROOT/release['payloads'][k]['path'], 'packed_upland_'+k) for k in ('lower', 'upper')})
    counts = np.zeros(held['held_components']+1, np.int64); lo_count = hi_count = released_count = 0
    same = subset = True
    for y in range(0, h, 47):
        v = primitive.rows(min(47, h-y)); b = bits.rows(min(47, h-y)); cls = v['cls']
        lo = np.unpackbits(b['lower'], axis=1, count=w, bitorder='little').astype(bool)
        hi = np.unpackbits(b['upper'], axis=1, count=w, bitorder='little').astype(bool)
        subset &= not bool((lo & ~hi).any()); lo_count += int(lo.sum()); hi_count += int(hi.sum())
        released = lut['released_final_id'][lut['provisional_to_final'][v['released_labels']]]
        prot = ((v['protect'] & np.uint8(0xbf)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (v['lake_id'] > 0)
        expected = np.isin(cls, (7, 9)) & prot & ~released
        actual = held_lut[v['held_labels']]
        same &= np.array_equal(actual > 0, expected)
        counts += np.bincount(actual.ravel(), minlength=len(counts)); released_count += int(released.sum())
    primitive.close(); bits.close()
    checks['whole_native_lower_is_subset_of_upper'] = subset
    checks['whole_native_support_counts_exact'] = {'lower': lo_count, 'upper': hi_count} == release['prepass_upland_support_cells']
    checks['every_native_held_pass_bit_matches_driver_candidate'] = same
    checks['whole_native_held_component_counts_exact'] = all(int(counts[r['label']]) == r['cells'] for r in held['components'])
    checks['whole_native_released_count_exact'] = released_count == held['source_released_cells']
    source_context = read(cfg['inputs']['source_context'])
    checks['inventory_and_legacy_land_have_same_main_component'] = all(max(source_context['components'][k]['records'], key=lambda r: r['px'])['label'] == 8 for k in ('inventory_land', 'legacy_land'))
    # Check the source-positive bounds and release flags against actual saved C29 fields.
    cores = [read(cfg['inputs'][k]) for k in ('carried_1', 'carried_2')]
    boxes = [r['bbox'] for r in cores]
    lower = packed_crops(release['payloads']['lower'], 'packed_upland_lower', boxes)
    high = packed_crops(release['payloads']['upper'], 'packed_upland_upper', boxes)
    pass_labels = member_crops(ROOT/release['payloads']['provisional']['path'], 'provisional_pass_component', boxes)
    for row, lo, hi, lab in zip(cores, lower, high, pass_labels):
        a = arrays(row['payload']); before = (a['upl_type'] > 0) & ~a['pass_col']
        checks[row['id']+'_actual_prepass_upland_inside_both_bounds'] = not bool((lo & ~before).any() or (before & ~hi).any())
        checks[row['id']+'_exact_saved_source_pass_release'] = np.array_equal(a['pass_col'], lut['released_final_id'][lut['provisional_to_final'][lab]])
        del a
    target = upper['targets'][0]['dilated_group_bbox']; clearances = []
    for r in held['components']:
        b = r['padded_bbox']
        dy = max(b[0]-(target[1]-1), target[0]-(b[1]-1), 0)
        dx = max(b[2]-(target[3]-1), target[2]-(b[3]-1), 0)
        clearances.append(dict(label=r['label'], conservative_minimum_chebyshev_pixels=max(dy, dx)))
    minimum = min(r['conservative_minimum_chebyshev_pixels'] for r in clearances)
    checks['every_possible_held_pass_effect_outside_24_pixel_target_buffer'] = minimum > 24
    checks['held_passes_cannot_join_target_through_4_pixel_group_dilation'] = minimum > 2*4+1
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_GLOBAL_PASS_SUPPORT_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks=checks, decisions=decisions,
        released_components=release['released_components'], unreleased_components=release['certified_unreleased_components'],
        held_components=held['held_components'], minimum_held_effect_clearance_pixels=minimum,
        component_clearances=clearances,
        scope='Unmodified C29 pass selection on every complete component under both bounds; exact native held-candidate equation and saved C29 cores. All possible D47 held-pass effects are outside the northern initial envelope and its grouping/buffer reach. Therefore held saddle/pocket preparation cannot change this target group. Actual zero-uplift margins, island source values, fitting groups and expanded fields remain unresolved.'))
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
