"""lb19 verify worker: independent recheck of the binding and calibration.

In a fresh process: (1) re-measures one bank example end to end through the
same existing reference code and requires exact equality with LEVEL_BANK.json;
(2) rechecks the envelope arithmetic over all stored per-example ranges;
(3) re-runs one fixture calibration seed and requires exact referee equality
with probe_r6; (4) verifies every recorded frame and report hash.
"""
import argparse, hashlib, json, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

from world_model.district_descriptors import CONDITIONING_KEYS, FLOORS_V2, conditioning_ranges, describe, reference_measures

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    root = a.root
    d = root / 'ChatGPT/world_model/evidence/lb19'
    read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
    bank = read(d / 'measure_r2/out/LEVEL_BANK.json')
    checks, ok = [], True

    for t, e in bank['examples'].items():
        for rec in (e['frame'], e['frame_record']):
            good = sha(root / rec['path']) == rec['sha256']
            checks.append(dict(check='frame_hash', target=t, path=rec['path'], passed=good)); ok &= good

    t = 'us_redriver'
    e = bank['examples'][t]
    info = read(root / e['frame_record']['path'])
    with np.load(root / e['frame']['path'], allow_pickle=False) as f:
        height, eligible = f['height_m'], f['eligible']
    measured = reference_measures(height, eligible, info['transform'][:6], e['consumer_contract'])
    report = describe([measured['landscape_context']], FLOORS_V2)
    good = report == e['descriptors']
    checks.append(dict(check='remeasure_exact', target=t, passed=good)); ok &= good
    good = conditioning_ranges(report) == e['conditioning_ranges']
    checks.append(dict(check='ranges_exact', target=t, passed=good)); ok &= good

    env = bank['class_envelope_proposal']
    for key in CONDITIONING_KEYS:
        rows = {n: x['conditioning_ranges'][key]['observed_range'] for n, x in bank['examples'].items()}
        supported = {n: r for n, r in rows.items() if r is not None}
        if key in env:
            good = (env[key]['observed_range'] == [min(r[0] for r in supported.values()),
                                                   max(r[1] for r in supported.values())]
                    and env[key]['examples_with_support'] == len(supported))
        else:
            good = not supported
        checks.append(dict(check='envelope', key=key, passed=good)); ok &= good

    probe = read(d / 'probe_r6/out/REPORT.json')
    row = next(r for r in probe['rows'] if r['case'] == 'fixture_25km' and r['seed'] == 20261112)
    import l3_plains_stage_v151 as producer
    from world_model.district_descriptors_v5 import generated_metric_summary
    frozen = d.parent / 'bf14/baseline_r1/out'
    cfg = read(frozen / 'CONFIG.json')
    assert sha(frozen / 'INPUTS.npz') == cfg['inputs_sha256']
    with np.load(frozen / 'INPUTS.npz', allow_pickle=False) as f:
        base, authored, context, ports = (f[k] for k in ('height_m', 'authored_fixed', 'context_fixed', 'outlets'))
    targets = dict(row['targets'])
    construction = dict(form='plains_feathered_graded_follow_level_v1', raise_relief_factor=2.0,
                        max_lower_m=1.55 * targets['relief_1km_mw_m'])
    z, stages, _ = producer.carve_reference_district_network_first_form(
        base, authored, context, ports, targets, seed=20261112, taper_m=cfg['taper_m'],
        metric_frame=cfg['frame'], enabled=True, construction=construction)
    distance = producer.district_control_distance(authored, context, cfg['frame'])
    summary = generated_metric_summary(z, distance >= cfg['taper_m'], cfg['frame'])
    good = summary['metrics'] == row['referee']
    checks.append(dict(check='calibration_deterministic', seed=20261112, passed=good)); ok &= good

    out = dict(written_utc=datetime.now(timezone.utc).isoformat(), passed=bool(ok), checks=checks)
    (a.out / 'VERIFY.json').write_text(json.dumps(out, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=bool(ok), checks=len(checks))))
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
