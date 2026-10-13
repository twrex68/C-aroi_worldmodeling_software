"""Bounded metadata inventory of reusable context and already verified saddles.

Geometric coverage is not a claim of completed numeric context assembly.
"""
import ast
import hashlib
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def contains(a, b):
    return a[0] <= b[0] < b[1] <= a[1] and a[2] <= b[2] < b[3] <= a[3]


def same(a, b):
    return a['path']==b['path'] and a['sha256']==b['sha256']


def saddle_code(path):
    source = path.read_text(encoding='utf-8'); tree = ast.parse(source); nodes = []
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id.startswith('PASS_')
                for target in n.targets for t in ([target] if isinstance(target, ast.Name) else (target.elts if isinstance(target, ast.Tuple) else []))):
            nodes.append(n)
        if isinstance(n, ast.FunctionDef) and n.name in ('_smooth01', '_grid_graph', '_geodesic', 'pass_geometry'):
            nodes.append(n)
    block = source[source.index('    ps_all = None; ps_rows = None;'):source.index('    fam_over = []')]
    return ast.dump(ast.Module(body=nodes, type_ignores=[]), include_attributes=False), block


def worker(report, profile):
    cfg = load_json(profile)
    for r in cfg['inputs'].values():
        bound(r)
    support = load_json(bound(cfg['inputs']['support']))
    sources = load_json(bound(cfg['inputs']['complete_sources']))
    membership = load_json(bound(cfg['inputs']['membership']))
    prior = load_json(bound(cfg['inputs']['prior_context_survey']))
    applied = load_json(bound(cfg['inputs']['saddle_application']))
    proof = load_json(bound(cfg['inputs']['saddle_verified']))
    assert not support['passed'] and all(d['passed'] for d in (sources, membership, prior, applied, proof))
    assert proof['saddle_application_verified'] and proof['inputs']['saddle_application']==cfg['inputs']['saddle_application']
    assert same(applied['inputs']['terrain'], sources['inputs']['terrain'])
    old_code = saddle_code(bound(applied['inputs']['driver']))
    new_code = saddle_code(bound(cfg['inputs']['driver']))
    assert old_code==new_code, 'Actual saddle definitions/arithmetic changed'
    providers = []; skipped = []
    for row in membership['regions']:
        doc = load_json(bound(row['source'])); assert doc['passed']
        terrain = doc['inputs'].get('terrain')
        if terrain is None or not same(terrain, sources['inputs']['terrain']):
            skipped.append(dict(initial_region=row['initial_region'], reason='Current terrain identity not identical; no implied compatibility')); continue
        providers.append(dict(kind='complete_source', initial_region=row['initial_region'], control=row['source'], native_bbox=doc['native_bbox']))
    for row in prior['regions']:
        local = load_json(bound(row['control'])); child = load_json(bound(row['profile']))
        terrain = child['inputs'].get('terrain')
        if terrain is None or not same(terrain, sources['inputs']['terrain']):
            continue
        assert prior['checks']['region_%03d_all_land_source_routing_and_coverage_checks'%row['initial_region']]
        providers.append(dict(kind='source_context', initial_region=row['initial_region'], control=row['control'],
            profile=row['profile'], native_bbox=local['native_bbox'], nonlocal_preparation_pending=not local['passed']))
    shaped = {r['global_label']: r for r in applied['shaped_records']}
    rows = []; checks = {}; expected_failed = set()
    for row in support['regions']:
        local = load_json(bound(row['control'])); label = row['initial_region']; box = row['context_bbox']
        failed = [k for k, v in local['checks'].items() if not v]
        contacts = row['held_pass_overlaps']
        if contacts:
            expected_failed.add('region_%03d_complete_component_and_context'%label)
            assert failed==['entire_extended_context_clear_of_held_pass_effects']
            assert contains(applied['native_bbox'], box)
            assert all(shaped[p['label']]['bbox']==p['padded_bbox'] for p in contacts)
        else:
            assert not failed and local['passed']
        available = [p for p in providers if contains(p['native_bbox'], box)]
        available.sort(key=lambda p: ((p['native_bbox'][1]-p['native_bbox'][0])*(p['native_bbox'][3]-p['native_bbox'][2]), p['kind'], p['initial_region']))
        rows.append(dict(initial_region=label, plan=row['control'], source=row['source'], context_bbox=box,
            reusable_provider=available[0] if available else None, covering_providers=len(available),
            held_passes=[p['label'] for p in contacts],
            saddle_application=cfg['inputs']['saddle_application'] if contacts else None,
            saddle_verified=cfg['inputs']['saddle_verified'] if contacts else None,
            source_context_assembled=False, saddle_context_applied=False, ready_for_native_preparation=False))
    actual_failed = {k for k, v in support['checks'].items() if not v}
    checks.update(all_failed_checks_explained_by_expanded_saddle_context=expected_failed==actual_failed,
        exact_existing_saddle_code_in_current_driver=old_code==new_code,
        every_affected_context_inside_verified_application=True,
        each_contact_has_complete_previously_shaped_pass=True,
        all59_source_regions_retained=len(rows)==len(sources['regions'])==59,
        no_failed_context_gate_silently_accepted=not support['passed'])
    dest = report.parent/'CARRAND_TEXTURE_CONTEXT_REUSE_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks, inputs=cfg['inputs'], regions=rows,
        wholly_covered_contexts=sum(r['reusable_provider'] is not None for r in rows),
        remaining_contexts_needing_coverage=[r['initial_region'] for r in rows if r['reusable_provider'] is None],
        saddle_context_regions=[r['initial_region'] for r in rows if r['held_passes']], skipped_source_providers=skipped,
        unchanged_saddle_block_sha256=hashlib.sha256(new_code[1].encode()).hexdigest(),
        full_driver_prepared=False, terrain_grown=False,
        scope='Metadata and original-code coverage proof only. Existing current-terrain sources can supply listed complete rectangles; numeric assembly and overlap checks remain. All five saddle-overlapping contexts lie wholly inside the independently verified Region121 application; copy exact fields without copying Region121 ownership, then re-prove local domain and context. The failed no-saddle support attempt stays failed.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
