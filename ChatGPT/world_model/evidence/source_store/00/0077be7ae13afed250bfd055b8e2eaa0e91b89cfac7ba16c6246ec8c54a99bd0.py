"""Derive expected noise calls from original recipe predicates and masks."""
import ast
import numpy as np
from carrand_bounded_job_v1 import load_json
from launch_carrand_scoped_worker_v5 import bound


def expected_noise_calls(cfg, full, core, first, second):
    tree = ast.parse(bound(cfg['inputs']['driver']).read_text(encoding='utf-8'))
    assignments = {node.targets[0].id: node.value for node in tree.body
                   if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)}
    families = ast.literal_eval(assignments['FAM_ROUGH2'])
    assert families == {3: (40., 0., .5), 5: (30., 0., 0.), 18: (30., 0., 0.)}
    assert ast.literal_eval(assignments['FJ_NOISE']) == ((25., .25), (8., .012))
    assert ast.literal_eval(assignments['FJ_WARP_BIG']) == (60., .30)
    args = load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    assert '--family-rough' in args and args[args.index('--family-rough-v')+1] == '2'
    assert '--fj-warp' not in args
    um = full['post_saddle_domain'] & (full['upl_type'] > 0)
    expected = set()
    if (um & (full['upl_type'] == 1)).any():
        expected.update(('fjord25', 'fjord8', 'fjord60'))
    if (um & (full['upl_type'] == 2)).any():
        expected.update(('upland12', 'upland4'))
    for code, spec in families.items():
        mask = core['post_saddle_domain'] & (core['family'] == code) & (core['upl_type'] == 0) & ~core['ps_rel']
        if mask.any():
            expected.update(('family12', 'family6', 'family3'))
            if spec[2] > 0:
                expected.update(('familyk16', 'familyk8', 'familyk4'))
    return dict(original_predicate_noise_calls_exact=set(first['noise_calls']) == set(second['noise_calls']) == expected,
                every_required_noise_operand_retained=expected <= set(cfg['noises']))
