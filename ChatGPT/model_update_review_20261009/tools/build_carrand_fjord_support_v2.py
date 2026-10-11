"""Fresh full-native fjord support inventory; retain Osul's active branch."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context
import build_carrand_families_v1 as families
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_fjord_support_v2.json'


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    ctx = load_json(paths['context']); prefix = load_json(paths['fields']); windows = ctx['windows']
    h, w = ctx['native_shape']; rows = {}; checks = []
    def check(name, value, **more):
        checks.append(dict(check=name, passed=bool(value), **more))
    stream = context.Members({'cls': (paths['partition'], 'cls'), 'lake_id': (paths['partition'], 'lake_id'), 'district': (paths['districts'], 'lp')})
    for y0 in range(0, h, 64):
        a = stream.rows(min(64, h-y0)); land = ~np.isin(a['cls'], (0, 1, 2)) & (a['lake_id'] == 0)
        for label in np.unique(a['district'][land]):
            if not label:
                continue
            yy, xx = np.nonzero(land & (a['district'] == label)); yy += y0; label = int(label)
            b = [int(yy.min()), int(yy.max()+1), int(xx.min()), int(xx.max()+1)]
            if label not in rows:
                rows[label] = dict(district_label=label, cells=0, bbox=b)
            r = rows[label]; old = r['bbox']; r['cells'] += len(yy)
            r['bbox'] = [min(old[0], b[0]), max(old[1], b[1]), min(old[2], b[2]), max(old[3], b[3])]
    stream.close()
    for rid, label in enumerate(sorted(rows), 1):
        rows[label]['source_region_id'] = rid
    district = reader.member_crops(paths['districts'], 'lp', [r['bbox'] for r in windows])
    records = []; lone_ids = set()
    for row, d in zip(windows, district):
        raw = families.payload(row); fields = families.payload(next(r for r in prefix['windows'] if r['id'] == row['id']))
        lone_ids.update(int(i) for i in np.unique(raw['lone_stamp_label']) if i)
        land = ~np.isin(raw['cls'], (0, 1, 2)) & (raw['lake_id'] == 0); reg = np.zeros(d.shape, np.uint8)
        for label in np.unique(d[land]):
            if label:
                reg[land & (d == label)] = rows[int(label)]['source_region_id']
        free = land & ~fields['source_protect'] & ~np.isin(raw['cls'], (4, 5))
        fj = (reg > 0) & free & np.isin(raw['cls'], (6, 8, 9, 11, 12))
        dest = report.with_name(row['id']+'_fjord_support.npz')
        with dest.open('xb') as f:
            np.savez_compressed(f, region=reg, eligible_fjord=fj, district_label=d, native_bbox=np.array(row['bbox'], np.int32))
        counts = dict(region_cells=int((reg > 0).sum()), eligible_fjord_cells=int(fj.sum()),
            lone_cells_in_region=int(((reg > 0) & (raw['cls'] == 5)).sum()))
        check(row['id']+'_eligible_dry_unprotected', not np.any(fj & (~land | fields['source_protect'])))
        records.append(dict(id=row['id'], bbox=row['bbox'], **counts,
            active_region_ids=np.unique(reg[reg > 0]).tolist(),
            fjord_stage_pending=bool(np.any(reg > 0)), payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
    components = [r for r in ctx['components']['lone_stamp']['records'] if r['label'] in lone_ids]
    check('all_connected_lone_metadata_present', {r['label'] for r in components} == lone_ids)
    boxes = [r['bbox'] for r in components]
    cls_values = reader.member_crops(paths['partition'], 'cls', boxes); district_values = reader.member_crops(paths['districts'], 'lp', boxes)
    comp_rows = []
    for row, cls, d in zip(components, cls_values, district_values):
        lab, _ = ndi.label(cls == 5, np.ones((3, 3), bool)); b = row['bbox']; y, x = divmod(row['first'], w)
        label = lab[y-b[0], x-b[2]]; mask = lab == label
        check('lone_'+str(row['label'])+'_complete', label > 0 and int(mask.sum()) == row['px'])
        labels, counts = np.unique(d[mask], return_counts=True)
        comp_rows.append(dict(label=row['label'], bbox=b, cells=int(mask.sum()),
            district_cells={str(int(i)):int(n) for i, n in zip(labels, counts)},
            recorded_summit_m=row['reference_max'], fjord_target_evaluation_pending=bool(np.any(d[mask] > 0))))
    check('original_fjord_profile_cannot_raise_selected_lones', all(r['recorded_summit_m'] > 2500. for r in comp_rows))
    # Original PCHIP peaks are bounded by 2500 m for |t| in [0,1], and w is
    # in [0,1]. Both complete selected lone summits already exceed that bound.
    for k, p in paths.items():
        check('unchanged_'+k, file_identity(p)['sha256'] == cfg['inputs'][k]['sha256'])
    out = report.with_name('CARRAND_FJORD_SUPPORT_v2.json')
    write_new_json(out, dict(inputs=cfg['inputs'], fjord_arguments=cfg['fjord_arguments'], native_shape=[h, w],
        complete_regions=[rows[i] for i in sorted(rows)], windows=records, complete_lone_components=comp_rows,
        checks=checks, fjord_lone_summits_unchanged_by_profile_bound=True,
        scope='Fresh authored-district fjord support using the exact v5 land predicate and full-native label order. Osul has an active fjord uplift branch. Four other windows have zero support. Axis/taper, coastal distance, globally normalized texture and eligible-cell uplift are still required.',
        fjord_pass_complete=False, fresh_stage_c_complete=False, runnable_uplift_field=False, terrain_adopted=False))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        fjord_support=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker, extra_sources=(Path(context.__file__),
        Path(families.__file__), Path(reader.__file__), Path(inventory.__file__))))
