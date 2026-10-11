"""Certify the inherited fjord branch is inactive in the five pilot windows."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import build_carrand_families_v1 as families
import inspect_carrand_source_support_v1 as reader
import inventory_carrand_v4 as inventory
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
PROFILE = PKG/'profiles/carrand_fjord_exclusion_v1.json'


def worker(report):
    cfg = load_json(PROFILE); paths = {k: ROOT/v['path'] for k, v in cfg['inputs'].items()}
    for k, p in paths.items():
        if file_identity(p)['sha256'] != cfg['inputs'][k]['sha256']:
            raise ValueError('Changed input '+k)
    ctx = load_json(paths['context']); fields = load_json(paths['fields'])
    if not all(c['passed'] for c in fields['checks']):
        raise ValueError('Unverified source prefix')
    if cfg['fjord_arguments'] != ['--slug', 'lp', '--districts', cfg['inputs']['districts']['path'], '--taper-km', '150', '--axis', 'snap']:
        raise ValueError('Changed fjord support configuration')
    # With authored districts and no --extend, original v5 assigns region only
    # on (district > 0) & land. Its axis and taper never expand that footprint.
    ids = set()
    for row in ctx['windows']:
        a = families.payload(row); ids.update(int(v) for v in np.unique(a['lone_stamp_label']) if v)
    components = [r for r in ctx['components']['lone_stamp']['records'] if r['label'] in ids]
    if {r['label'] for r in components} != ids:
        raise ValueError('Missing complete lone component metadata')
    boxes = [r['bbox'] for r in ctx['windows']]+[r['bbox'] for r in components]
    district = reader.member_crops(paths['districts'], 'lp', boxes)
    checks = []; component_records = []
    def check(name, value, **extra):
        checks.append(dict(check=name, passed=bool(value), **extra))
    cls_components = reader.member_crops(paths['partition'], 'cls', [r['bbox'] for r in components])
    for r, cls, d in zip(components, cls_components, district[len(ctx['windows']):]):
        lab, _ = ndi.label(cls == 5, np.ones((3, 3), bool))
        y, x = divmod(r['first'], ctx['native_shape'][1]); b = r['bbox']; li = lab[y-b[0], x-b[2]]
        mask = lab == li; overlap = int(((d > 0) & mask).sum())
        check('lone_'+str(r['label'])+'_complete_without_fjord', li > 0 and int(mask.sum()) == r['px'] and overlap == 0,
            complete_cells=int(mask.sum()), fjord_cells=overlap)
        component_records.append(dict(label=r['label'], bbox=b, cells=int(mask.sum()), fjord_overlap_cells=overlap))
    for row, d in zip(ctx['windows'], district):
        check(row['id']+'_outside_author_fjord_district', not np.any(d > 0), district_cells=int((d > 0).sum()))
    if not all(c['passed'] for c in checks):
        write_new_json(report, dict(passed=False, checks=checks)); return
    records = []
    for row in fields['windows']:
        before = families.payload(row); raw = families.payload(next(r for r in ctx['windows'] if r['id'] == row['id']))
        result = {k.replace('_before_uplands', '_before_lone_clusters'): v.copy() for k, v in before.items()}
        shape = raw['cls'].shape
        result.update(upl_type_before_lone_clusters=np.zeros(shape, np.uint8),
            upl_group_before_lone_clusters=np.zeros(shape, np.int32), upl_mean_before_lone_clusters=np.zeros(shape, np.float32),
            upl_peak_before_lone_clusters=np.zeros(shape, np.float32),
            lone_target_before_lone_clusters=np.where(raw['cls'] == 5, before['ceiling_before_uplands'], 0.).astype(np.float32))
        check(row['id']+'_all_prior_fields_exact', all(np.array_equal(v, result[k.replace('_before_uplands', '_before_lone_clusters')]) for k, v in before.items()))
        dest = report.with_name(row['id']+'_before_lone_clusters.npz')
        with dest.open('xb') as f:
            np.savez_compressed(f, **result)
        records.append(dict(id=row['id'], bbox=row['bbox'], payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
    for k, p in paths.items():
        check('unchanged_'+k, file_identity(p)['sha256'] == cfg['inputs'][k]['sha256'])
    out = report.with_name('CARRAND_BEFORE_LONE_CLUSTERS_v1.json')
    write_new_json(out, dict(inputs=cfg['inputs'], fjord_arguments=cfg['fjord_arguments'], windows=records,
        complete_lone_components=component_records, checks=checks, fjord_modified_cells=0,
        scope='Exact zero-support specialization of the original authored-district fjord branch in these five windows, including whole connected lone stamps. No full fjord raster or global fjord noise/height solve is claimed.',
        fjord_branch_complete_for_windows=True, lone_cluster_pass_complete=False, fresh_stage_c_complete=False,
        runnable_uplift_field=False, terrain_adopted=False))
    write_new_json(report, dict(passed=all(c['passed'] for c in checks), checks=checks,
        before_lone_clusters=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))


if __name__ == '__main__':
    raise SystemExit(bounded.run(__file__, PROFILE, worker,
        extra_sources=(Path(families.__file__), Path(reader.__file__), Path(inventory.__file__))))
