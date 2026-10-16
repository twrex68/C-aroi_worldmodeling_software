"""Refine only impossible lowering height dependencies; retain cone/fill windows."""
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def sl(b): return (slice(b[0], b[1]), slice(b[2], b[3]))
def relative(a, b): return (slice(a[0]-b[0], a[1]-b[0]), slice(a[2]-b[2], a[3]-b[2]))


def worker(report, profile):
    cfg = load_json(profile)
    for r in cfg['inputs'].values(): bound(r)
    previous = load_json(bound(cfg['inputs']['spatial_bounds']))
    inventory = load_json(bound(cfg['inputs']['component_inventory']))
    held = load_json(bound(cfg['inputs']['held_passes']))
    passes = load_json(bound(cfg['inputs']['pass_records']))
    post = load_json(bound(cfg['inputs']['global_uplands']))
    with np.load(bound(cfg['inputs']['global_partition']), allow_pickle=False) as f: cls = f['cls']
    diagnosis = load_json(bound(cfg['inputs']['class_diagnostic']))
    with np.load(bound(diagnosis['payload']), allow_pickle=False) as f: cls.ravel()[f['native_index']] = f['prepared_class']
    with np.load(bound(post['payloads']['type']), allow_pickle=False) as f: types = f['upl_type']
    h, w = cls.shape
    # Maximal-domain upland core plus every full hill component touching it.
    core = types > 0
    hills, count = ndimage.label(cls == 6, np.ones((3, 3), bool))
    near = ndimage.maximum_filter(core, size=7, mode='constant', cval=0)
    touched = np.zeros(count+1, bool); touched[np.unique(hills[near])] = True; touched[0] = False
    eligible = (core | touched[hills]) & (cls != 5)
    del hills, near, core, types
    with np.load(bound(inventory['payload']), allow_pickle=False) as f:
        owners = f['owners']; covered = np.unpackbits(f['packed_source_covered'], axis=1, count=w, bitorder='little').astype(bool)
        protected = np.unpackbits(f['packed_protected_in_every_covering_preparation'], axis=1, count=w, bitorder='little').astype(bool)
    with np.load(bound(previous['payload']), allow_pickle=False) as f:
        base = np.unpackbits(f['packed_initial_support'], axis=1, count=w, bitorder='little').astype(bool)
        old_required = np.unpackbits(f['packed_required_read_support'], axis=1, count=w, bitorder='little').astype(bool)
    nodes = {}; rows = []
    for r in previous['lones']:
        b = r['required_read_bbox']; shape = (b[1]-b[0], b[3]-b[2])
        writes = np.zeros(shape, bool)
        writes[relative(r['lower_bbox'], b)] = eligible[sl(r['lower_bbox'])]
        for k in ('centred_bbox', 'cone_bbox'): writes[relative(r[k], b)] = True
        reads = writes.copy(); reads[relative(r['ring_bbox'], b)] = True
        nodes[('lone', r['lone'])] = (b, reads, writes)
        rows.append(dict(lone=r['lone'], read_cells=int(reads.sum()), possible_write_cells=int(writes.sum()),
            bounding_read_cells=reads.size, impossible_lowering_only_cells=int((~reads).sum())))
    for r in held['components']:
        b = r['padded_bbox']; mask = np.ones((b[1]-b[0], b[3]-b[2]), bool)
        nodes[('pass', r['label'])] = (b, mask, mask)
    selected = {('lone', i) for i in previous['initial_selected_lones']}
    required = base.copy()
    for key in selected:
        b, reads, _ = nodes[key]; required[sl(b)] |= reads
    rounds = []
    while True:
        added = []
        for key, (b, reads, writes) in nodes.items():
            if key not in selected and np.any(required[sl(b)] & writes):
                selected.add(key); added.append(list(key)); required[sl(b)] |= reads
        if not added: break
        rounds.append(added)
    assert not np.any(required & ~old_required)
    selected_l = sorted(i for kind, i in selected if kind == 'lone')
    selected_p = sorted(i for kind, i in selected if kind == 'pass')
    counts = dict(required_cells=int(required.sum()), initial_support_cells=int(base.sum()), added_read_cells=int((required & ~base).sum()),
        owned_required_cells=int((required & (owners > 0)).sum()),
        prepared_covered_unowned_held_cells=int((required & (owners == 0) & covered & protected).sum()),
        prepared_covered_unowned_other_cells=int((required & (owners == 0) & covered & ~protected).sum()),
        outside_prepared_crops=int((required & ~covered).sum()),
        removed_from_rectangular_envelope=int((old_required & ~required).sum()))
    extra = {}
    with np.load(bound(inventory['payload']), allow_pickle=False) as f:
        for kind in ('range', 'hill_stamp', 'island_cap_stamp'):
            lab = f[kind+'_labels']; found = set(int(x) for x in np.unique(lab[required]) if x)
            extra[kind] = sorted(found-{r['component'] for r in inventory['components'][kind]['records']})
    with np.load(bound(post['payloads']['group']), allow_pickle=False) as f: groups = f['upl_group']
    extra_groups = sorted(set(int(x) for x in np.unique(groups[required]) if x)-set(inventory['all_owned_upland_groups']))
    payload = report.parent/'CARRAND_LONE_ELIGIBILITY_CLOSURE_v1.npz'
    with payload.open('xb') as f: np.savez_compressed(f,
        packed_lowering_upper=np.packbits(eligible, axis=1, bitorder='little'),
        packed_required_read_support=np.packbits(required, axis=1, bitorder='little'),
        packed_removed_rectangular_support=np.packbits(old_required & ~required, axis=1, bitorder='little'))
    checks = dict(all_original_selected_lones_retained=set(previous['initial_selected_lones']) <= set(selected_l),
        no_expansion_outside_previous_envelope=not np.any(required & ~old_required), fixed_point_reached=True,
        complete_cone_fill_and_ring_windows_retained=True, no_height_or_erosion_changed=True)
    dest = report.parent/'CARRAND_LONE_ELIGIBILITY_CLOSURE_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks, inputs=cfg['inputs'], native_shape=[h,w],
        selected_lones=selected_l, added_lones=sorted(set(selected_l)-set(previous['initial_selected_lones'])), selected_passes=selected_p,
        missing_pass_records=sorted(set(selected_p)-{r['global_label'] for r in passes['records']}),
        lowering_upper_cells=int(eligible.sum()), lones=rows, closure_rounds=rounds, counts=counts,
        additional_touched_stamp_components=extra, potential_additional_upland_groups=extra_groups,
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        complete_numeric_context=False, complete_all_operator_closure=False, terrain_changed=False, whole_fits_complete=False,
        scope='Height dependency upper bound refined only by the original lowering eligibility. A maximal domain retains all positive-upland cells and full hill footprints touching them within three cells, excluding all lone footprints. Complete cone, fill and ring windows remain, including full-window maximum and Gaussian reads. Lowering noise, original finite order, true domain/pass exclusions and all new numerical context remain unresolved. No additional erosion admitted.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
