"""Retain actual whole-native held-pass candidates after proven C29 release."""
import ast
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_source_context_v1 import Members, overlaps
from carrand_lone_membership_v1 import ReturningComponents, final_map
from export_carrand_global_pass_release_v1 import writer

PROFILE = PKG/'profiles/carrand_held_pass_support_v1.json'


def worker(report):
    cfg = load_json(PROFILE)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    release = read(cfg['inputs']['release']); upper = read(cfg['inputs']['upper'])
    assert release['all_pass_release_decisions_certified']
    lut = arrays(release['payloads']['classification'])
    tree = ast.parse((ROOT/cfg['inputs']['driver']['path']).read_text(encoding='utf-8'))
    names = {'PASS_CLS', 'PASS_PAD_PX', 'PASS_MIN_PX'}
    nodes = [n for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in n.targets)]
    constants = {}; exec(compile(ast.Module(nodes, []), '<driver-pass-bounds>', 'exec'), constants)
    assert constants['PASS_CLS'] == (7, 9)
    ref = release['payloads']['provisional']; assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    source = Members(dict(cls=(ROOT/cfg['inputs']['partition']['path'], 'cls'),
        lake_id=(ROOT/cfg['inputs']['partition']['path'], 'lake_id'),
        protect=(ROOT/cfg['inputs']['aux']['path'], 'protect'),
        labels=(ROOT/ref['path'], 'provisional_pass_component')))
    h, w = source.shape; builder = ReturningComponents(w, [])
    payload = report.parent/'CARRAND_HELD_PASS_SUPPORT_v1.npz'
    native_released = held_count = 0
    with ExitStack() as stack:
        stream = writer(stack, payload, 'provisional_held_pass_component', (h, w), 'int32')
        for y in range(0, h, 64):
            v = source.rows(min(64, h-y)); cls = v['cls']
            pcol = lut['released_final_id'][lut['provisional_to_final'][v['labels']]]
            prot = ((v['protect'] & np.uint8(0xbf)) > 0) | np.isin(cls, (0, 1, 2, 3)) | (v['lake_id'] > 0)
            prot &= ~pcol
            cand = np.isin(cls, constants['PASS_CLS']) & prot & ~pcol
            native_released += int(pcol.sum()); held_count += int(cand.sum())
            zero = np.zeros(cls.shape, np.float32)
            labels = builder.add(cand, y, zero, zero); stream.write(labels.tobytes())
    source.close(); stats, _ = builder.finish([0, h, 0, w]); mapping = final_map(builder, stats)
    lut_path = report.parent/'CARRAND_HELD_PASS_REMAP_v1.npz'
    with lut_path.open('xb') as f:
        np.savez_compressed(f, provisional_to_final=mapping)
    boxes = {tuple(t['dilated_group_bbox']) for t in upper['targets']}; assert len(boxes) == 1
    target_box = list(next(iter(boxes))); pad = constants['PASS_PAD_PX']; rows = []
    for r in stats['records']:
        b = r['bbox']; padded = [max(0, b[0]-pad), min(h, b[1]+pad), max(0, b[2]-pad), min(w, b[3]+pad)]
        rows.append(dict(label=r['label'], cells=r['px'], bbox=b, first=r['first'], padded_bbox=padded,
            intersects_contact_upper_bbox=overlaps(padded, target_box),
            below_driver_size_threshold=r['px'] < constants['PASS_MIN_PX']))
    checks = dict(source_released_count_exact=native_released == sum(r['px'] for r in release['components'] if r['source_pass_col']),
                  held_count_equals_complete_components=held_count == stats['pixels'],
                  no_uncertain_source_release=release['uncertain_components'] == 0)
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_HELD_PASS_SUPPORT_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_shape=[h, w],
        constants={k: constants[k] for k in sorted(names)}, source_released_cells=native_released,
        held_cells=held_count, held_components=stats['n_components'], components=rows, contact_upper_bbox=target_box,
        potential_contact_components=[r['label'] for r in rows if r['intersects_contact_upper_bbox'] and not r['below_driver_size_threshold']],
        payloads={k: dict(path=p.relative_to(ROOT).as_posix(), **file_identity(p)) for k, p in (('provisional', payload), ('remap', lut_path))},
        scope='Exact D47 candidate components after certified C29 class-7 release, before saddle shaping. Driver effects lie inside each 36-pixel padded box. Bbox overlap is conservative; a listed contact needs actual geometry. No elevations, pass floors or final growth domain are claimed.'))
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
