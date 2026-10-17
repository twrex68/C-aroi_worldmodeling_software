"""Author-approved thirty-minute continuation; numerical and other limits unchanged."""
import argparse
import copy
from pathlib import Path
import sys
from carrand_bounded_job_v3 import ROOT, PKG, load_json, run
from launch_carrand_source_worker_v3 import worker
from carrand_native_scope_validation_v1 import bound, validate_policy as previous_validate

AUTHOR_REPLY = '30 minutes (1,800 seconds)'
QUESTION_ID = '["request_user_input_async","call_2fa5ab099bbd405dbc56912f800e5ff8",0]'


def validate_policy(cfg):
    path = bound(cfg['execution']['policy']); policy = load_json(path)
    approval_path = bound(policy['approval']); approval = load_json(approval_path)
    previous_path = bound(approval['previous_scoped_policy']); previous = load_json(previous_path)
    if approval['author_reply'] != AUTHOR_REPLY or approval['question_item_id'] != QUESTION_ID:
        raise ValueError('Time-limit author direction differs')
    if not approval['approved'] or approval['scope_id'] != previous['scope_id']:
        raise ValueError('Time-limit approval absent or scope changed')
    if policy['supersedes'] != approval['previous_scoped_policy']:
        raise ValueError('Previous policy binding differs')
    expected = copy.deepcopy(previous)
    expected.update(schema='bounded-host-scoped-policy-v4', approval=policy['approval'],
                    supersedes=approval['previous_scoped_policy'])
    expected['limits']['wall_seconds'] = 1800
    if policy != expected or approval['approved_limits'] != expected['limits']:
        raise ValueError('Only the approved wall-time change is allowed')
    old_cfg = copy.deepcopy(cfg)
    old_cfg['execution']['policy'] = approval['previous_scoped_policy']
    old_path, extra = previous_validate(old_cfg)
    if old_path != previous_path or previous['limits']['wall_seconds'] != 600:
        raise ValueError('Previous policy chain differs')
    return path, [approval_path, previous_path, *extra]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--report', type=Path, required=True)
    parsed, _ = parser.parse_known_args()
    stem = parsed.report.parent.stem if parsed.report.name == 'worker.json' else parsed.report.stem
    profile = PKG / 'profiles' / (stem + '.json'); cfg = load_json(profile)
    policy, extra = validate_policy(cfg)
    if not load_json(bound(cfg['inputs']['runtime_probe']))['passed']:
        raise ValueError('Runtime probe failed')
    deps = load_json(bound(cfg['inputs']['provenance_dependencies']))
    extra.extend(bound(ref) for ref in deps['sources'])
    extra.append(bound(cfg['worker_source']))
    assert not any(k == 'numpy' or k.startswith('scipy') for k in sys.modules)
    raise SystemExit(run(__file__, profile, lambda report: worker(report, profile),
                         extra_sources=tuple(extra), policy_path=policy))
