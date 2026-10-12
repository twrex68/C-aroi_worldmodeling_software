"""Retain exact whole-native hole membership from the verified source kernel."""
import ast
import inspect
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members
from carrand_lone_membership_v1 import ReturningComponents, final_map
from export_carrand_global_pass_release_v1 import writer
import build_carrand_enclosed_holes_v1 as original

PROFILE = PKG/'profiles/carrand_global_holes_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    prior = read(cfg['inputs']['holes']); geometry = read(cfg['inputs']['metrics'])
    source = Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'], 'cls'),
        lake_id=(ROOT/cfg['inputs']['partition']['path'], 'lake_id'), protect=(ROOT/cfg['inputs']['aux']['path'], 'protect')))
    h, w = source.shape; provisional = report.parent/'CARRAND_GLOBAL_HOLE_PROVISIONAL_v1.npz'
    class Retaining(ReturningComponents):
        instance = None
        def __init__(self, *args):
            super().__init__(*args); Retaining.instance = self
        def add(self, *args):
            labels = super().add(*args); stream.write(labels.tobytes())
    tree = ast.parse(inspect.getsource(original.scan))
    class Retain(ast.NodeTransformer):
        def visit_Attribute(self, node):
            if isinstance(node.value, ast.Name) and node.value.id == 'context' and node.attr == 'Components':
                return ast.copy_location(ast.Name('Retaining', ast.Load()), node)
            return self.generic_visit(node)
    tree = ast.fix_missing_locations(Retain().visit(tree)); env = dict(original.__dict__, Retaining=Retaining)
    exec(compile(tree, original.__file__+'[retain-labels-only]', 'exec'), env)
    with ExitStack() as stack:
        stream = writer(stack, provisional, 'provisional_hole_component', (h, w), 'int32')
        result, _, _ = env['scan'](source, [], geometry['dy_km']*geometry['dx_km'], 1000.)
    checks = dict(all_original_hole_component_decisions_exact=all(prior[k] == v for k, v in result.items()))
    builder = Retaining.instance; stats, _ = builder.finish([0, h, 0, w]); mapping = final_map(builder, stats)
    accepted = np.zeros(stats['n_components']+1, bool); accepted[result['accepted_labels']] = True
    final = report.parent/'CARRAND_GLOBAL_HOLES_v1.npz'; source = Members(dict(labels=(provisional, 'provisional_hole_component')))
    count = 0
    with ExitStack() as stack:
        stream = writer(stack, final, 'packed_hole_enclosed', (h, w//8), 'uint8')
        for y in range(0, h, 64):
            mask = accepted[mapping[source.rows(min(64, h-y))['labels']]]
            count += int(mask.sum()); stream.write(np.packbits(mask, axis=1, bitorder='little').tobytes())
    source.close(); checks['retained_accepted_cells_exact'] = count == result['accepted_cells']
    remap = report.parent/'CARRAND_GLOBAL_HOLE_REMAP_v1.npz'
    with remap.open('xb') as f: np.savez_compressed(f, provisional_to_final=mapping, accepted_final_id=accepted)
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_GLOBAL_HOLES_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_shape=[h, w], **result,
        payloads={k: dict(path=p.relative_to(ROOT).as_posix(), **file_identity(p)) for k, p in
                  (('provisional', provisional), ('membership', final), ('remap', remap))},
        scope='Retention-only hook on the previously verified complete-native enclosed-hole classifier. All original component decisions and counts replay exactly. The saved mask replaces rectangular support bounds; uplift inside each hole still requires the numeric source recipe.'))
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
