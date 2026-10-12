"""Explicitly authorized northern pilots; shared serial lock and lazy imports."""
import argparse
from pathlib import Path
import sys
from carrand_bounded_job_v3 import ROOT, PKG, load_json, file_identity, run
from launch_carrand_source_worker_v3 import worker


def bound(ref):
    path = ROOT/ref['path']
    if file_identity(path) != {k: ref[k] for k in ('sha256', 'bytes')}:
        raise ValueError('Changed scoped execution dependency: '+str(path))
    return path


def validate_policy(cfg):
    execution = cfg['execution']; path = bound(execution['policy']); policy = load_json(path)
    approval_path = bound(policy['approval']); approval = load_json(approval_path)
    proposal_path = bound(approval['proposal']); proposal = load_json(proposal_path)
    original_path = bound(policy['prior_policy']); original = load_json(original_path)
    if execution['scope_id'] != 'carrand-northern-connected-group' or policy['scope_id'] != execution['scope_id'] or approval['scope_id'] != execution['scope_id']:
        raise ValueError('Outside approved scope')
    if not (policy['approved'] and policy['active'] and approval['approved']) or approval['author_reply'] != 'Approved':
        raise ValueError('Approval absent')
    expected = dict(original['limits'], memory_bytes=4294967296, output_bytes=134217728)
    if policy['limits'] != expected or approval['approved_limits'] != expected or proposal['proposed_limits'] != expected:
        raise ValueError('Limits do not match exact approved proposal')
    if not policy['serial_jobs'] or policy['automatic_retry'] or not policy['stop_on_native_fault']:
        raise ValueError('Execution protections differ')
    phase = execution['phase']
    if phase not in ('geometry', 'preparation', 'growth', 'recovery') or phase not in policy['allowed_phases']:
        raise ValueError('Unknown pilot phase')
    required = {'geometry': 0, 'preparation': 1, 'growth': 2, 'recovery': 1}[phase]
    gates = execution['prerequisites']
    if len(gates) < required:
        raise ValueError('Preceding-stage receipts required')
    for ref in gates:
        receipt = load_json(bound(ref))
        if not receipt['passed'] or receipt['accounting']['active_processes'] != 0:
            raise ValueError('Preceding stage failed or remains active')
    return path, [approval_path, proposal_path, original_path, *(bound(r) for r in gates)]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False); parser.add_argument('--report', type=Path, required=True)
    parsed, _ = parser.parse_known_args()
    stem = parsed.report.parent.stem if parsed.report.name == 'worker.json' else parsed.report.stem
    profile = PKG/'profiles'/(stem+'.json'); cfg = load_json(profile)
    policy, extra = validate_policy(cfg)
    probe = load_json(bound(cfg['inputs']['runtime_probe']))
    if not probe['passed']: raise ValueError('Runtime probe failed')
    deps = load_json(bound(cfg['inputs']['provenance_dependencies']))
    extra.extend(bound(ref) for ref in deps['sources']); extra.append(bound(cfg['worker_source']))
    assert not any(k == 'numpy' or k.startswith('scipy') for k in sys.modules)
    raise SystemExit(run(__file__, profile, lambda report: worker(report, profile), extra_sources=tuple(extra), policy_path=policy))
