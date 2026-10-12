"""Retain complete source domains around the three tributary-contact mountains.

The western source domain includes the complete accepted lone-cluster footprint.
These are source-preparation windows, not independently draining driver tiles.
"""
import ast
import io
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
import carrand_source_context_v1 as context
import inspect_carrand_source_support_v1 as crops

PROFILE = PKG/'profiles/carrand_contact_support_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    paths = {k: ROOT/r['path'] for k, r in cfg['inputs'].items()}
    for k, path in paths.items():
        assert file_identity(path)['sha256'] == cfg['inputs'][k]['sha256'], k
    contacts = read(cfg['inputs']['contacts'])
    previous = read(cfg['inputs']['original_context'])
    membership = read(cfg['inputs']['membership'])
    regions = read(cfg['inputs']['regional_support'])
    h, w = previous['native_shape']
    domains = []
    # Preserve complete accepted source clusters when either target stamp
    # overlaps them. Rejected clusters do not expand the source domain.
    for mountain in contacts['components']:
        active = [r for r in membership['components'] if r['accepted'] and
                  context.overlaps(mountain['component_bbox'], r['bbox'])]
        boxes = [mountain['component_bbox']] + [r['bbox'] for r in active]
        guard = cfg['guard_cells']
        box = [max(0, min(b[0] for b in boxes)-guard),
               min(h, max(b[1] for b in boxes)+guard),
               max(0, min(b[2] for b in boxes)-guard),
               min(w, max(b[3] for b in boxes)+guard)]
        found = next((r for r in domains if r['bbox'] == box), None)
        if found is not None:
            found['target_components'].append(mountain['label'])
        else:
            domains.append(dict(id='contact_domain_'+str(len(domains)+1), bbox=box,
                                target_components=[mountain['label']],
                                accepted_cluster_ids=[r['label'] for r in active]))
    boxes = [r['bbox'] for r in domains]
    summary, windows = context.scan(paths['partition'], paths['z13'], paths['reference'],
                                    boxes, [0, h, 0, w], block_rows=64)
    checks = {}
    for kind, stats in summary['components'].items():
        old = previous['components'][kind]
        current = {r['label']: r for r in stats['records']}
        checks[kind+'_prior_global_metadata_exact'] = (
            stats['n_components'] == old['n_components'] and stats['pixels'] == old['pixels'] and
            all(current[r['label']] == r for r in old['records']))
    district = crops.member_crops(paths['fjord_districts'], 'lp', boxes)
    protect = crops.member_crops(paths['aux'], 'protect', boxes)
    records = []
    for domain, a, d, bits in zip(domains, windows, district, protect):
        b = domain['bbox']
        source_protect = ((bits & np.uint8(0xbf)) > 0) | np.isin(a['cls'], (0, 1, 2, 3)) | (a['lake_id'] > 0)
        free = ~source_protect & ~np.isin(a['cls'], (4, 5))
        a.update(raw_protect=bits, fjord_district=d, native_bbox=np.asarray(b, np.int32))
        lone_ids = np.unique(a['lone_stamp_label'])
        lones = []
        for r in summary['components']['lone_stamp']['records']:
            if r['label'] not in lone_ids: continue
            m = a['lone_stamp_label'] == r['label']
            lones.append(dict(label=r['label'], bbox=r['bbox'], total_cells=r['px'],
                              retained_cells=int(m.sum()), complete=int(m.sum()) == r['px'],
                              fjord_cells_retained=int(np.count_nonzero(m & (d > 0)))))
        for target in domain['target_components']:
            src = next(r for r in contacts['components'] if r['label'] == target)
            m = a['lone_stamp_label'] == target
            checks['target_'+str(target)+'_complete_in_source_domain'] = int(m.sum()) == src['component_cells']
            raw = arrays(src['payload']); oldbox = src['native_bbox']
            sl = (slice(oldbox[0]-b[0], oldbox[1]-b[0]), slice(oldbox[2]-b[2], oldbox[3]-b[2]))
            checks['target_'+str(target)+'_earlier_raw_arrays_exact'] = all(np.array_equal(a[new][sl], raw[old]) for
                new, old in [('cls','cls'), ('lake_id','legacy_lake_id'), ('raw_protect','raw_protect'),
                             ('z13','z13'), ('reference','reference')])
        land_bodies = {}
        for kind in ('legacy_land', 'inventory_land'):
            ids = set(map(int, np.unique(a[kind+'_label'])))-{0}
            land_bodies[kind] = [r for r in summary['components'][kind]['records'] if r['label'] in ids]
        rec = dict(domain, context_cells=int(a['cls'].size),
                   class_counts={str(int(k)): int(v) for k,v in zip(*np.unique(a['cls'], return_counts=True))},
                   source_protected_cells=int(source_protect.sum()),
                   fjord_district_counts={str(int(k)): int(v) for k,v in zip(*np.unique(d, return_counts=True))},
                   eligible_fjord_cells=int(np.count_nonzero((d > 0) & free & np.isin(a['cls'], (6,8,9,11,12)))),
                   regional_overlaps=[r for r in regions['all_region_bounds'] if context.overlaps(b,r['native_bbox'])],
                   lone_components=lones, land_bodies=land_bodies)
        records.append(rec)
    assert all(checks.values()), checks
    # Compress first so publication cannot exceed the existing work-root budget.
    encoded = []
    for a in windows:
        buf=io.BytesIO(); np.savez_compressed(buf, **a); encoded.append(buf.getvalue())
    assert sum(map(len,encoded)) < 7*1024*1024, 'Source support exceeds bounded output allowance'
    for rec, data in zip(records, encoded):
        path = report.parent/(rec['id']+'_source_support_v1.npz')
        with path.open('xb') as f: f.write(data)
        rec['payload'] = dict(path=path.relative_to(ROOT).as_posix(), **file_identity(path))
    result = dict(passed=True, checks=checks, inputs=cfg['inputs'], native_shape=[h,w],
                  domains=records, components=summary['components'], guard_cells=cfg['guard_cells'],
                  scope='Complete original source identities and primitives with all accepted lone-cluster bounds included. Actual memberships, fjord/regional/island fields, current datum carry and driver grouping remain separate; these windows are not claimed as independent terrain tiles.')
    dest=report.parent/'CARRAND_CONTACT_SUPPORT_v1.json'; write_new_json(dest,result)
    write_new_json(report,dict(passed=True,checks=checks,
        domains=[{k:r[k] for k in ('id','bbox','target_components','accepted_cluster_ids','eligible_fjord_cells')} for r in records],
        control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__ == '__main__':
    local=Path(__file__).parent; seen=set(); queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen: seen.add(child); queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
