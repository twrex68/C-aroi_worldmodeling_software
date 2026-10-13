"""Measure original preparation predicates and whole island-group support."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_small_region_context_v1 import context


def ref(path):
    return dict(path=path.relative_to(ROOT).as_posix(), **file_identity(path))


def worker(report, profile):
    cfg = load_json(profile)
    for r in cfg['inputs'].values():
        bound(r)
    survey = load_json(bound(cfg['inputs']['context_survey']))
    groups = load_json(bound(cfg['inputs']['global_groups']))
    assert survey['passed'] and groups['passed']
    whole = {r['group']: r for r in groups['groups']}
    rows = []; checks = {}
    for row in survey['regions']:
        child = load_json(bound(row['profile']))
        prior = load_json(bound(row['control']))
        a, box, core, _ = context(child)
        dom = a['post_saddle_domain']; um = dom & (a['upl_type'] > 0)
        core_mask = np.zeros(dom.shape, bool); core_mask[core] = True
        needed = ndi.binary_dilation(core_mask, np.ones((3,3), bool), iterations=20)
        closure = []
        for group in np.unique(a['upl_group'][needed & um & (a['upl_type'] == 3)]):
            b = whole[int(group)]['bbox']
            inside = box[0] <= b[0] < b[1] <= box[1] and box[2] <= b[2] < b[3] <= box[3]
            closure.append(dict(group=int(group), global_bbox=b, all_members_inside_context=inside))
        names = set()
        if (um & (a['upl_type'] == 1)).any():
            names.update(('fjord25','fjord8','fjord60'))
        if (um & (a['upl_type'] == 2)).any():
            names.update(('upland12','upland4'))
        for code in (3, 5, 18):
            if (core_mask & dom & (a['family'] == code) & (a['upl_type'] == 0)).any():
                names.update(('family12','family6','family3'))
                if code == 3:
                    names.update(('familyk16','familyk8','familyk4'))
        # Full-sheet execution enters the transient block. A locally empty UM
        # must be handled explicitly before using a cropped execution adapter.
        local = dict(context_closure_verified=prior['passed'],
            entire_context_without_held_pass_effects=prior['checks']['whole_context_clear_of_held_pass_effects'],
            all_island_group_maximum_operands_present=all(r['all_members_inside_context'] for r in closure),
            transient_block_has_actual_local_upland=bool(um.any()))
        local = {k: bool(v) for k, v in local.items()}
        checks['region_%03d_ready_for_existing_preparation_adapter' % row['initial_region']] = all(local.values())
        rows.append(dict(initial_region=row['initial_region'], profile=row['profile'], context_proof=row['control'],
            checks=local, native_bbox=prior['native_bbox'], core_bbox=load_json(bound(row['plan']))['native_bbox'],
            context_cells=dom.size, context_upland_cells=int(um.sum()),
            owned_upland_cells=int((a['saved_own'] & um).sum()), required_noise_names=sorted(names),
            island_group_closure=closure, owned_cells=int(a['saved_own'].sum()),
            full_driver_prepared=False))
    unresolved = [dict(initial_region=r['initial_region'], failed_checks=[k for k,v in r['checks'].items() if not v])
                  for r in rows if not all(r['checks'].values())]
    dest = report.parent/'CARRAND_REMAINING_DRIVER_REQUIREMENTS_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], regions=rows,
        all_preparation_requirements_satisfied=not unresolved, unresolved_regions=unresolved,
        required_noise_regions={name:[r['initial_region'] for r in rows if name in r['required_noise_names']]
                               for name in sorted({n for r in rows for n in r['required_noise_names']})},
        scope='Read-only inventory of original preparation predicates and whole group maximum dependencies. Passed records successful measurement; unresolved requirements block actual driver preparation. No terrain or recipe changes.'))
    write_new_json(report, dict(passed=True, control=ref(dest)))
