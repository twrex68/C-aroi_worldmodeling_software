"""Bind the dynamic sheet transform and prove the retained v1 arrays unchanged."""
import ast
import hashlib
from pathlib import Path
import zipfile
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read
import export_carrand_global_upland_eligibility_v1 as original

PROFILE = PKG/'profiles/carrand_global_upland_eligibility_v2.json'
original.PROFILE = PROFILE


def member_identities(path):
    result = {}
    with zipfile.ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            digest = hashlib.sha256(); size = 0
            with archive.open(name) as stream:
                while data := stream.read(1024*1024):
                    digest.update(data); size += len(data)
            result[name] = dict(bytes=size, sha256=digest.hexdigest())
    return result


def worker(report):
    cfg = load_json(PROFILE); ref = cfg['inputs']['transform']; path = ROOT/ref['path']
    assert (original.SGEO.REFIT/'lp/candidate_transform.json').resolve() == path.resolve()
    before = file_identity(path); assert before['sha256'] == ref['sha256']
    delegated = report.with_name('eligibility_worker.json'); original.worker(delegated)
    result = read(load_json(delegated)['control']); previous = read(cfg['inputs']['previous'])
    checks = dict(transform_identity_unchanged_after_run=file_identity(path) == before,
        all_prior_independent_predicate_checks_passed=read(cfg['inputs']['previous_verification'])['passed'])
    payloads = {}
    for key, value in result['payloads'].items():
        old = previous['payloads'][key]
        assert file_identity(ROOT/old['path'])['sha256'] == old['sha256']
        current = member_identities(ROOT/value['path']); prior = member_identities(ROOT/old['path'])
        checks[key+'_every_NPY_member_byte_exact'] = current == prior
        payloads[key] = dict(current=value, previous=old, member_identities=current)
    for key in ('native_shape', 'prepass_upland_cells', 'island_cells_added_to_guaranteed_support',
                'false_possible_cells_removed', 'eligible_inventory_bodies', 'built_contract_memberships',
                'legacy_components', 'unresolved_plain_recipe_interactions'):
        checks[key+'_unchanged'] = result[key] == previous[key]
    assert all(checks.values()), checks
    proof = report.parent/'CARRAND_GLOBAL_UPLAND_ELIGIBILITY_REPLAY_v2.json'
    write_new_json(proof, dict(passed=True, inputs=cfg['inputs'], checks=checks, payloads=payloads,
        control=load_json(delegated)['control'],
        scope='Current replay explicitly binds the geometry transform before and after use. Every uncompressed NPY member and classification record matches v1 exactly; its independent original-predicate checks therefore apply to these current arrays. The v1 run had an omitted direct transform binding and remains retained.'))
    write_new_json(report, dict(passed=True, checks=checks, control=load_json(delegated)['control'],
        replay=dict(path=proof.relative_to(ROOT).as_posix(), **file_identity(proof))))


if __name__ == '__main__':
    roots = (Path(__file__).parent, ROOT/'v3_new_world/modeling/scripts'); seen = set(); queue = [Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names = [node.module] if isinstance(node, ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node, ast.Import) else []
            for name in names:
                child = next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()), None)
                if child is not None and child not in seen:
                    seen.add(child); queue.append(child)
    raise SystemExit(run(__file__, PROFILE, worker, extra_sources=tuple(sorted(seen))))
