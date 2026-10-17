"""Author-approved ten-minute, four-core / 12 GB / 256 MiB northern pilots."""
import argparse
from pathlib import Path
import sys
from carrand_bounded_job_v3 import ROOT, PKG, load_json, file_identity, run
from launch_carrand_source_worker_v3 import worker

AUTHOR_REPLY = 'update time limit'
SCOPE = 'carrand-northern-connected-group'
REQUIRED = {'policy-check': set(), 'checkpoint-check': set(),
            'preparation': {'native_source', 'geometry'},
            'growth': {'native_source', 'driver_preparation', 'native_grid', 'native_trunk', 'checkpoint'},
            'recovery': {'growth'}}


def bound(ref):
    path = ROOT / ref['path']
    if file_identity(path) != {k: ref[k] for k in ('sha256', 'bytes')}:
        raise ValueError('Changed scoped execution dependency: ' + str(path))
    return path


def validate_policy(cfg):
    execution = cfg['execution']; path = bound(execution['policy']); policy = load_json(path)
    approval_path = bound(policy['approval']); approval = load_json(approval_path)
    original_path = bound(policy['prior_policy']); original = load_json(original_path)
    previous_path = bound(approval['previous_scoped_policy']); previous = load_json(previous_path)
    proposal_path = bound(approval['responds_to_proposal'])
    if any(r['scope_id'] != SCOPE for r in (execution, policy, approval)):
        raise ValueError('Outside authorized scope')
    if not (policy['approved'] and policy['active'] and approval['approved']):
        raise ValueError('Approval absent')
    if approval['author_reply'] != AUTHOR_REPLY:
        raise ValueError('Author resource direction differs')
    ceiling_path = bound(approval['resource_ceiling_approval'])
    ceiling = load_json(ceiling_path)
    output = approval['delayed_output_approval']
    output_proposal_path = bound(output['proposal'])
    if ceiling['author_reply'] != 'Max memory allocation can be as high as 4 cores and 12 gb mem':
        raise ValueError('CPU/RAM ceiling direction differs')
    if output['answer'] != 'Approve 8 GiB / 256 MiB pilots (Recommended)':
        raise ValueError('Output approval differs')
    proposal = load_json(proposal_path)
    if proposal['requested_limits']['wall_seconds'] != 600:
        raise ValueError('Time proposal differs')
    expected = dict(original['limits'], memory_bytes=12_000_000_000,
                    cpu_count=4, output_bytes=268435456, wall_seconds=600)
    if previous['limits'] != dict(expected, output_bytes=134217728, wall_seconds=120):
        raise ValueError('Previous policy differs')
    if policy['limits'] != expected or approval['approved_limits'] != expected:
        raise ValueError('Limits do not match explicit resource direction')
    if not policy['serial_jobs'] or policy['automatic_retry'] or not policy['stop_on_native_fault']:
        raise ValueError('Execution protections differ')
    phase = execution['phase']
    if phase not in REQUIRED or phase not in policy['allowed_phases']:
        raise ValueError('Unknown pilot phase')
    if phase not in ('growth','recovery') or cfg.get('initial_region') != 195:
        raise ValueError('Native admission is scoped to region195 growth/recovery')
    native = load_json(bound(cfg['inputs']['native_inputs']))
    if not (native['passed'] and native.get('native_working_inputs_verified') and native.get('branch') == 'native' and native.get('initial_region') == 195 and native['model_shape'] == native['native_shape'] == [2569,1974] and native['native_floor_cells'] == 0):
        raise ValueError('Verified native195 identity-grid inputs required')
    gates = execution['prerequisites']; stages = [r['stage'] for r in gates]
    if len(stages) != len(set(stages)) or not REQUIRED[phase].issubset(stages):
        raise ValueError('Named preceding-stage receipts required')
    extra = [approval_path, original_path, previous_path, proposal_path, ceiling_path, output_proposal_path]
    for gate in gates:
        rp, cp = bound(gate['receipt']), bound(gate['control'])
        receipt, control = load_json(rp), load_json(cp)
        if not receipt['passed'] or receipt['accounting']['active_processes'] != 0 or not control['passed']:
            raise ValueError('Preceding stage failed or remains active')
        # Every gate must be the actual control published by this receipt.
        if receipt['result'].get('control') != gate['control']:
            raise ValueError('Receipt and control are not bound together')
        if gate['stage'] == 'driver_preparation' and not control.get('full_driver_prepared'):
            raise ValueError('Source inventory is not completed driver preparation')
        if gate['stage'] == 'resampling' and not control.get('full_resampling_verified'):
            raise ValueError('Resampling not verified')
        if gate['stage'] == 'native_grid' and (gate['control'] != cfg['inputs']['native_inputs'] or not control.get('native_working_inputs_verified') or control.get('branch') != 'native'):
            raise ValueError('Native grid receipt does not prove the selected inputs')
        if gate['stage'] == 'native_trunk' and gate['control'] != cfg['inputs']['native_trunk_proof']:
            raise ValueError('Native trunk proof binding differs')
        if gate['stage'] == 'checkpoint' and not control.get('exact_recovery_verified'):
            raise ValueError('Checkpoint recovery not verified')
        if gate['stage'] == 'growth' and not control.get('full_growth_step_verified'):
            raise ValueError('Full growth step not verified')
        extra.extend((rp, cp))
    return path, extra


if __name__ == '__main__':
    parser = argparse.ArgumentParser(add_help=False); parser.add_argument('--report', type=Path, required=True)
    parsed, _ = parser.parse_known_args()
    stem = parsed.report.parent.stem if parsed.report.name == 'worker.json' else parsed.report.stem
    profile = PKG / 'profiles' / (stem + '.json'); cfg = load_json(profile)
    policy, extra = validate_policy(cfg)
    if not load_json(bound(cfg['inputs']['runtime_probe']))['passed']:
        raise ValueError('Runtime probe failed')
    deps = load_json(bound(cfg['inputs']['provenance_dependencies']))
    extra.extend(bound(ref) for ref in deps['sources']); extra.append(bound(cfg['worker_source']))
    assert not any(k == 'numpy' or k.startswith('scipy') for k in sys.modules)
    raise SystemExit(run(__file__, profile, lambda report: worker(report, profile),
                         extra_sources=tuple(extra), policy_path=policy))
